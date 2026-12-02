"""Sinh test plan JMeter (.jmx) cho một workflow REST, theo 4 kịch bản Load / Stress / Spike / Soak.

Dùng:  python -I build_jmx.py <Load|Stress|Spike|Soak> plans/<MSSV>_<Scenario>_<YYYYMMDD>.jmx

Đây là bản đã qua review ở HW05 (workflow W2 của EShop). Các khối dựng sẵn đã sửa đúng những lỗi AI từng mắc:
- Ignore Status cho assertion kỳ vọng mã 4xx (C1);
- timer làm con của từng sampler (C2);
- Module Controller cho Stress (C4);
- assertion login kiểm đúng user (C5);
- data_dir tham số hóa (C6);
- startnextloop khi lỗi (C7);
- tên alias listener đúng (C10: StatVisualizer, không phải StatsVisualizer).

Để áp dụng cho nhóm endpoint khác: viết lại w2_workflow() (danh sách request, extractor, assertion), main_csvs() và
setup_group(); các hàm *_plan() giữ nguyên cấu trúc tải. Không dùng JSR223/Groovy (Groovy 3 không chạy trên Java 25).
"""
import sys
import zlib
from xml.sax.saxutils import escape as esc


def prop(kind, name, value):
    return f'<{kind}Prop name="{name}">{esc(str(value))}</{kind}Prop>'


def s(name, v): return prop("string", name, v)
def b(name, v): return prop("bool", name, "true" if v else "false")
def i(name, v): return prop("int", name, v)
def l(name, v): return prop("long", name, v)


def node(xml, children=()):
    return xml + "\n<hashTree>\n" + "\n".join(children) + "\n</hashTree>"


def el(tag, gui, test, name, body, enabled=True):
    return (f'<{tag} guiclass="{gui}" testclass="{test}" testname="{esc(name, {'"': '&quot;'})}" enabled="{"true" if enabled else "false"}">'
            + body + f"</{tag}>")


# ---------- config ----------
def udv(name, pairs):
    args = "".join(
        f'<elementProp name="{k}" elementType="Argument">{s("Argument.name", k)}{s("Argument.value", v)}'
        f'{s("Argument.metadata", "=")}</elementProp>' for k, v in pairs)
    return el("Arguments", "ArgumentsPanel", "Arguments", name,
              f'<collectionProp name="Arguments.arguments">{args}</collectionProp>')


def http_defaults():
    body = ('<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" '
            'testclass="Arguments" testname="User Defined Variables"><collectionProp name="Arguments.arguments"/></elementProp>'
            + s("HTTPSampler.domain", "${HOST}") + s("HTTPSampler.port", "${PORT}") + s("HTTPSampler.protocol", "http")
            + s("HTTPSampler.contentEncoding", "UTF-8") + s("HTTPSampler.implementation", "HttpClient4")
            + s("HTTPSampler.connect_timeout", "5000") + s("HTTPSampler.response_timeout", "30000"))
    return el("ConfigTestElement", "HttpDefaultsGui", "ConfigTestElement", "HTTP Request Defaults (EShop backend)", body)


def headers(name, pairs):
    hs = "".join(f'<elementProp name="" elementType="Header">{s("Header.name", k)}{s("Header.value", v)}</elementProp>'
                 for k, v in pairs)
    return el("HeaderManager", "HeaderPanel", "HeaderManager", name, f'<collectionProp name="HeaderManager.headers">{hs}</collectionProp>')


def csv(name, filename, variables, share="shareMode.all"):
    body = (s("delimiter", ",") + s("fileEncoding", "UTF-8") + s("filename", filename) + b("ignoreFirstLine", True)
            + b("quotedData", True) + b("recycle", True) + s("shareMode", share) + b("stopThread", False)
            + s("variableNames", variables))
    return el("CSVDataSet", "TestBeanGUI", "CSVDataSet", name, body)


# ---------- samplers ----------
def http(name, method, path, body=None, params=None):
    if body is not None:
        args = ('<elementProp name="HTTPsampler.Arguments" elementType="Arguments"><collectionProp name="Arguments.arguments">'
                '<elementProp name="" elementType="HTTPArgument">' + b("HTTPArgument.always_encode", False)
                + s("Argument.value", body) + s("Argument.metadata", "=") + '</elementProp></collectionProp></elementProp>')
        raw = b("HTTPSampler.postBodyRaw", True)
    else:
        items = "".join(
            f'<elementProp name="{k}" elementType="HTTPArgument">{b("HTTPArgument.always_encode", True)}'
            f'{s("Argument.value", v)}{s("Argument.metadata", "=")}{b("HTTPArgument.use_equals", True)}{s("Argument.name", k)}</elementProp>'
            for k, v in (params or []))
        args = ('<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" '
                f'testclass="Arguments" testname="User Defined Variables"><collectionProp name="Arguments.arguments">{items}</collectionProp></elementProp>')
        raw = ""
    body_xml = (raw + args + s("HTTPSampler.path", path) + s("HTTPSampler.method", method)
                + b("HTTPSampler.follow_redirects", True) + b("HTTPSampler.auto_redirects", False)
                + b("HTTPSampler.use_keepalive", True) + b("HTTPSampler.DO_MULTIPART_POST", False))
    return el("HTTPSamplerProxy", "HttpTestSampleGui", "HTTPSamplerProxy", name, body_xml)


def json_extract(name, var, path, default="NOT_FOUND"):
    body = s("JSONPostProcessor.referenceNames", var) + s("JSONPostProcessor.jsonPathExprs", path) + s("JSONPostProcessor.match_numbers", "1") + s("JSONPostProcessor.defaultValues", default)
    return el("JSONPostProcessor", "JSONPostProcessorGui", "JSONPostProcessor", name, body)


# test_type: 1 Matches, 2 Contains, 8 Equals, 16 Substring
def resp_assert(name, field, test_type, patterns, ignore_status=False):
    pats = "".join(f'<stringProp name="{zlib.crc32(p.encode())}">{esc(p)}</stringProp>' for p in patterns)
    body = (f'<collectionProp name="Asserion.test_strings">{pats}</collectionProp>' + s("Assertion.custom_message", "")
            + s("Assertion.test_field", field) + b("Assertion.assume_success", ignore_status) + i("Assertion.test_type", test_type))
    return el("ResponseAssertion", "AssertionGui", "ResponseAssertion", name, body)


def code_is(code, ignore_status=False):
    return resp_assert(f"Response code = {code}" + (" (Ignore Status)" if ignore_status else ""), "Assertion.response_code", 8, [code], ignore_status)
def body_has(text): return resp_assert(f"Body contains \"{text}\"", "Assertion.response_data", 16, [text])


def json_assert(name, path, expected=None):
    body = (s("JSON_PATH", path) + s("EXPECTED_VALUE", expected or "") + b("JSONVALIDATION", expected is not None)
            + b("EXPECT_NULL", False) + b("INVERT", False) + b("ISREGEX", False))
    return el("JSONPathAssertion", "JSONPathAssertionGui", "JSONPathAssertion", name, body)


def duration(ms):
    return el("DurationAssertion", "DurationAssertionGui", "DurationAssertion", f"Duration ≤ {ms} ms", s("DurationAssertion.duration", ms))


def uniform_timer(name, offset_ms, range_ms):
    return el("UniformRandomTimer", "UniformRandomTimerGui", "UniformRandomTimer", name,
              s("ConstantTimer.delay", offset_ms) + s("RandomTimer.range", range_ms))


def constant_timer(name, ms):
    return el("ConstantTimer", "ConstantTimerGui", "ConstantTimer", name, s("ConstantTimer.delay", ms))


def loop(name, n):
    return el("LoopController", "LoopControlPanel", "LoopController", name, b("LoopController.continue_forever", True) + s("LoopController.loops", n))


def if_ctrl(name, cond):
    return el("IfController", "IfControllerPanel", "IfController", name,
              s("IfController.condition", cond) + b("IfController.evaluateAll", False) + b("IfController.useExpression", True))


def thread_group(name, threads, ramp, duration_s, delay_s="0", setup=False, loops="-1", on_error="continue"):
    ctrl = (f'<elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" '
            f'testclass="LoopController" testname="Loop Controller">{b("LoopController.continue_forever", False)}'
            f'{s("LoopController.loops", loops)}</elementProp>')
    body = (s("ThreadGroup.on_sample_error", on_error) + ctrl + s("ThreadGroup.num_threads", threads)
            + s("ThreadGroup.ramp_time", ramp) + b("ThreadGroup.scheduler", not setup)
            + s("ThreadGroup.duration", "" if setup else duration_s) + s("ThreadGroup.delay", "" if setup else delay_s)
            + b("ThreadGroup.same_user_on_next_iteration", True))
    if setup:
        return el("SetupThreadGroup", "SetupThreadGroupGui", "SetupThreadGroup", name, body)
    return el("ThreadGroup", "ThreadGroupGui", "ThreadGroup", name, body)


def listener(gui, name):
    cfg = ('<objProp><name>saveConfig</name><value class="SampleSaveConfiguration"><time>true</time><latency>true</latency>'
           '<timestamp>true</timestamp><success>true</success><label>true</label><code>true</code><message>true</message>'
           '<threadName>true</threadName><dataType>true</dataType><encoding>false</encoding><assertions>true</assertions>'
           '<subresults>true</subresults><responseData>false</responseData><samplerData>false</samplerData><xml>false</xml>'
           '<fieldNames>true</fieldNames><responseHeaders>false</responseHeaders><requestHeaders>false</requestHeaders>'
           '<responseDataOnError>false</responseDataOnError><saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>'
           '<assertionsResultsToSave>0</assertionsResultsToSave><bytes>true</bytes><sentBytes>true</sentBytes><url>true</url>'
           '<threadCounts>true</threadCounts><idleTime>true</idleTime><connectTime>true</connectTime></value></objProp>')
    return el("ResultCollector", gui, "ResultCollector", name, b("ResultCollector.error_logging", False) + cfg + s("filename", ""))


AUTH = lambda: headers("Authorization: Bearer token", [("Authorization", "Bearer ${token}")])


# ---------- building blocks ----------
def setup_group():
    return node(thread_group("setUp – Đăng ký tài khoản và tạo mã perf", "1", "1", "", setup=True, loops="1"), [
        node(loop("Đăng ký 200 tài khoản VU", "200"), [
            node(csv("CSV setUp users.csv", "${__P(data_dir,../data)}/users.csv", "name,email,password,address", "shareMode.group")),
            node(http("SETUP register user", "POST", "/api/register",
                      '{"name":"${name}","email":"${email}","password":"${password}"}'), [node(code_is("200"))]),
        ]),
        node(loop("Đăng ký 10 tài khoản lockout", "10"), [
            node(csv("CSV setUp lockout_users.csv", "${__P(data_dir,../data)}/lockout_users.csv", "lname,lemail,lpassword,lwrong", "shareMode.group")),
            node(http("SETUP register lockout user", "POST", "/api/register",
                      '{"name":"${lname}","email":"${lemail}","password":"${lpassword}"}'), [node(code_is("200"))]),
        ]),
        node(http("SETUP admin login", "POST", "/api/login", '{"email":"${ADMIN_EMAIL}","password":"${ADMIN_PASSWORD}"}'), [
            node(code_is("200")), node(json_extract("admin_token", "admin_token", "$.token"))]),
        node(csv("CSV perf_coupons.csv", "${__P(data_dir,../data)}/perf_coupons.csv",
                 "pc_code,pc_type,pc_value,pc_min,pc_expired,pc_max_uses", "shareMode.group")),
        node(http("SETUP create perf coupon", "POST", "/api/admin/coupons",
                  '{"code":"${pc_code}","type":"${pc_type}","discount_value":${pc_value},"min_order_amount":${pc_min},'
                  '"expired_at":"${pc_expired}","max_uses_per_user":${pc_max_uses}}'), [
            node(headers("Authorization: Bearer admin_token", [("Authorization", "Bearer ${admin_token}")])),
            # 200 = vừa tạo; 500 UNIQUE = mã đã có từ lần chạy trước (backend chưa restart) -> vẫn dùng được
            node(resp_assert("Tạo mới hoặc mã đã tồn tại (Ignore Status)", "Assertion.response_data", 2, ["Coupon created|UNIQUE constraint failed: coupons.code"], True)),
        ]),
    ])


def w2_workflow(think):
    """7 request của W2. Trả về list node (để đặt trong Thread Group hoặc Test Fragment)."""
    return [
        node(http("01 POST /api/login", "POST", "/api/login", '{"email":"${email}","password":"${password}"}'), [
            node(code_is("200")), node(json_assert("Có token", "$.token")), node(json_assert("Đúng user đăng nhập", "$.user.email", "${email}")),
            node(json_extract("token", "token", "$.token")), node(json_extract("user_id", "user_id", "$.user.id"))]),
        node(http("02 GET /api/categories", "GET", "/api/categories"), [
            think(),
            node(code_is("200")), node(json_assert("Có 3 danh mục", "$.length()", "3"))]),
        node(http("03 GET /api/products?search=", "GET", "/api/products", params=[("search", "${keyword}")]), [
            think(),
            node(code_is("200")), node(json_assert("Số kết quả = expected_count", "$.length()", "${expected_count}"))]),
        node(http("04 POST /api/cart", "POST", "/api/cart", '{"product_id":${product_id},"quantity":${quantity}}'), [
            think(),
            node(AUTH()), node(code_is("200")), node(body_has("Added to cart"))]),
        node(http("05 POST /api/apply-coupon", "POST", "/api/apply-coupon",
                  '{"code":"${code}","total_amount":${__jexl3("${cart_total_override}" == "" ? ${line_total} : "${cart_total_override}")},'
                  '"user_id":${user_id}}'), [
            think(),
            node(code_is("${expected_status}", True)), node(body_has("${expected_message}")),
            node(json_extract("coupon_id", "coupon_id", "$.coupon_id")),
            node(json_extract("final_amount", "final_amount", "$.final_amount"))]),
        node(if_ctrl("Chỉ thanh toán khi áp mã thành công", '${__jexl3("${expected_status}" == "200")}'), [
            node(http("06 POST /api/checkout", "POST", "/api/checkout",
                      '{"total_amount":${final_amount},"shipping_address":"${address}"}'), [
            think(),
                node(AUTH()), node(code_is("200")), node(json_assert("Có orderId", "$.orderId")),
                node(json_extract("orderId", "orderId", "$.orderId"))]),
            node(http("07 POST /api/coupon-usage", "POST", "/api/coupon-usage", '{"coupon_id":${coupon_id}}'), [
            think(),
                node(AUTH()), node(code_is("200")), node(body_has("Usage recorded"))]),
        ]),
    ]


def main_csvs():
    return [
        node(csv("CSV users.csv", "${__P(data_dir,../data)}/users.csv", "name,email,password,address")),
        node(csv("CSV keywords.csv", "${__P(data_dir,../data)}/keywords.csv", "keyword,expected_count")),
        node(csv("CSV products.csv", "${__P(data_dir,../data)}/products.csv", "product_id,product_name,price,quantity,line_total")),
        node(csv("CSV coupons.csv", "${__P(data_dir,../data)}/coupons.csv", "code,cart_total_override,expected_status,expected_message")),
    ]


def lockout_group(duration_expr):
    return node(thread_group("Lockout probe – sai mật khẩu trên tài khoản riêng", "${__P(probe_threads,2)}", "1", duration_expr), [
        node(csv("CSV lockout_users.csv", "${__P(data_dir,../data)}/lockout_users.csv", "lname,lemail,lpassword,lwrong")),
        node(constant_timer("Mỗi lần thử cách 10 s", "10000")),
        node(http("L1 POST /api/login (sai mật khẩu)", "POST", "/api/login", '{"email":"${lemail}","password":"${lwrong}"}'), [
            # 401 = sai mật khẩu (chưa khóa); 403 = tài khoản đã bị khóa. Cả hai đều là phản hồi đúng của cơ chế khóa
            node(resp_assert("Response code 401 hoặc 403 (Ignore Status)", "Assertion.response_code", 1, ["401|403"], True))]),
    ])


def plan(name, comment, children):
    body = (s("TestPlan.comments", comment) + b("TestPlan.functional_mode", False) + b("TestPlan.tearDown_on_shutdown", True)
            + b("TestPlan.serialize_threadgroups", False)
            + '<elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" '
              'testclass="Arguments" testname="User Defined Variables"><collectionProp name="Arguments.arguments"/></elementProp>')
    root = node(el("TestPlan", "TestPlanGui", "TestPlan", name, body), children)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">\n<hashTree>\n'
            + root + "\n</hashTree>\n</jmeterTestPlan>\n")


COMMON = lambda: [
    node(udv("Biến chung", [("HOST", "${__P(host,localhost)}"), ("PORT", "${__P(port,3000)}"),
                            ("ADMIN_EMAIL", "admin@eshop.com"), ("ADMIN_PASSWORD", "Admin123!")])),
    node(http_defaults()),
    node(headers("Content-Type: application/json", [("Content-Type", "application/json")])),
]


def think_factory(offset_ms, range_ms, label):
    return lambda: node(uniform_timer(label, offset_ms, range_ms))


def fragment(name, children):
    return node(el("TestFragmentController", "TestFragmentControllerGui", "TestFragmentController", name, ""), children)


def module(name, path):
    items = "".join(f'<stringProp name="{zlib.crc32(x.encode())}">{esc(x)}</stringProp>' for x in path)
    return el("ModuleController", "ModuleControllerGui", "ModuleController", name,
              f'<collectionProp name="ModuleController.node_path">{items}</collectionProp>')


def load_plan(name):
    dur = "${__P(duration,360)}"
    think = think_factory("1000", "2000", "Think-time 1–3 s")
    main = node(thread_group("Load – 20 VU, ramp-up 60 s, 6 phút", "${__P(threads,20)}", "${__P(rampup,60)}", dur, on_error="startnextloop"),
                main_csvs() + [node(duration(2000))] + w2_workflow(think))
    return plan(name, "HW05 – 23120017 – Load test workflow W2 (login → categories → search → cart → apply-coupon → checkout → coupon-usage)",
                COMMON() + [setup_group(), main, lockout_group(dur), node(listener("SummaryReport", "Summary Report"))])


def stress_plan(name):
    """Tải bậc thang 50 → 150 → 300 → 600 → 1200 VU, mỗi bậc STEP giây (mặc định 60 s), think-time 0–0,2 s.
    Hiệu chỉnh theo lượt dò 30/11: backend bão hòa khoảng 1.700 RPS từ khoảng 300 VU.
    Workflow viết MỘT lần trong Test Fragment, 5 bậc gọi lại qua Module Controller."""
    step = "${__P(step,60)}"
    steps = [(1, 50), (2, 100), (3, 150), (4, 300), (5, 600)]
    frag_name = "Fragment – Workflow W2 (7 request)"
    think = think_factory("${__P(think_min,0)}", "${__P(think_range,200)}", "Think-time 0–0,2 s (đẩy tải tới điểm bão hòa)")
    frag = fragment(frag_name, w2_workflow(think))
    groups = []
    for k, add in steps:
        delay = f"${{__jexl3({step} * {k - 1})}}"
        dur = f"${{__jexl3({step} * {6 - k})}}"
        groups.append(node(
            thread_group(f"Stress – bậc {k}: +{add} VU (tổng {sum(a for _, a in steps[:k])})", f"${{__P(t{k},{add})}}",
                         "${__P(rampup,20)}", dur, delay, on_error="startnextloop"),
            main_csvs() + [node(module("Gọi workflow W2", ["Test Plan", name, frag_name]))]))
    total = f"${{__jexl3({step} * 5)}}"
    return plan(name, "HW05 – 23120017 – Stress test workflow W2: tải bậc thang 50/150/300/600/1200 VU, mỗi bậc 1 phút, think-time 0–0,2 s",
                COMMON() + [frag, setup_group()] + groups + [lockout_group(total), node(listener("StatVisualizer", "Aggregate Report"))])


def spike_plan(name):
    """Nền 10 VU suốt 300 s; đột biến +150 VU trong 5 s ở giây 120, giữ 60 s, rồi về nền để quan sát hồi phục."""
    total = "${__P(total,300)}"
    think = think_factory("1000", "1000", "Think-time 1–2 s")
    base = node(thread_group("Spike – nền 10 VU", "${__P(base_threads,10)}", "10", total, on_error="startnextloop"),
                main_csvs() + w2_workflow(think))
    spike = node(thread_group("Spike – đột biến +150 VU trong 5 s", "${__P(spike_threads,150)}", "${__P(spike_ramp,5)}",
                              "${__P(spike_hold,60)}", "${__P(spike_at,120)}", on_error="startnextloop"), main_csvs() + w2_workflow(think))
    vrt = el("ResultCollector", "ViewResultsFullVisualizer", "ResultCollector", "View Results Tree (chỉ lỗi)",
             b("ResultCollector.error_logging", True) + s("filename", ""))
    return plan(name, "HW05 – 23120017 – Spike test workflow W2: nền 10 VU, đột biến 150 VU trong 5 s tại giây 120, giữ 60 s",
                COMMON() + [setup_group(), base, spike, lockout_group(total), node(vrt)])


def soak_plan(name):
    """Soak 12 phút ở khoảng 70% RPS ổn định tối đa đo ở Stress (khoảng 1.290 RPS → mục tiêu khoảng 900 RPS).
    Stress bậc 1: 50 VU khoảng 480 RPS; bậc 2: 150 VU khoảng 1.230 RPS → nội suy khoảng 100 VU ≈ 900 RPS (think-time 0–0,2 s)."""
    dur = "${__P(duration,720)}"
    think = think_factory("${__P(think_min,0)}", "${__P(think_range,200)}", "Think-time 0–0,2 s (giống Stress)")
    main = node(thread_group("Soak – 100 VU, ramp-up 60 s, 12 phút", "${__P(threads,100)}", "${__P(rampup,60)}", dur, on_error="startnextloop"),
                main_csvs() + w2_workflow(think))
    sdw = el("ResultCollector", "SimpleDataWriter", "ResultCollector", "Simple Data Writer",
             b("ResultCollector.error_logging", False) + s("filename", ""))
    return plan(name, "HW05 – 23120017 – Soak test workflow W2: 100 VU (khoảng 70% RPS ổn định tối đa), 12 phút, tìm ngưỡng chịu tải và trần RAM",
                COMMON() + [setup_group(), main, lockout_group(dur), node(sdw)])


if __name__ == "__main__":
    scenario, out = sys.argv[1], sys.argv[2]
    name = out.replace("\\", "/").split("/")[-1].removesuffix(".jmx")
    xml = {"Load": load_plan, "Stress": stress_plan, "Spike": spike_plan, "Soak": soak_plan}[scenario](name)
    open(out, "w", encoding="utf-8", newline="\n").write(xml)
    print("wrote", out)
