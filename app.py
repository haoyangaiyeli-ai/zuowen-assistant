import streamlit as st
from openai import OpenAI
from aip import AipOcr
from PIL import Image
import io

# ──────────────────────────────────────
# 读取 API 配置
# ──────────────────────────────────────
client = OpenAI(
    api_key=st.secrets["DEEPSEEK_API_KEY"],
    base_url=st.secrets["DEEPSEEK_BASE_URL"]
)

# 百度OCR配置（需要在 .streamlit/secrets.toml 中添加）
BAIDU_APP_ID = st.secrets["BAIDU_APP_ID"]
BAIDU_API_KEY = st.secrets["BAIDU_API_KEY"]
BAIDU_SECRET_KEY = st.secrets["BAIDU_SECRET_KEY"]

ocr_client = AipOcr(BAIDU_APP_ID, BAIDU_API_KEY, BAIDU_SECRET_KEY)

# ──────────────────────────────────────
# 页面设置
# ──────────────────────────────────────
st.set_page_config(page_title="作文批改助手", page_icon="📝", layout="wide")
st.title("📝 AI 作文批改助手")
st.caption("支持粘贴文字或上传作文图片 → 云端OCR识别 → 基于高考标准多维批改")

# ──────────────────────────────────────
# 侧边栏：语言选择与使用说明
# ──────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 批改设置")
    language = st.radio("选择作文语言：", ["🇨🇳 中文", "🇬🇧 English"], horizontal=False)
    st.divider()
    st.markdown("**使用方式**\n\n- **直接输入**：粘贴作文文字\n- **图片上传**：拍照上传作文，云端OCR自动识别文字")
    st.divider()
    st.markdown("**重要声明**\nAI 生成内容仅供参考，最终评价请由教师审核把关。")

# ──────────────────────────────────────
# 系统提示词（保持原有完整版）
# ──────────────────────────────────────
ENGLISH_PROMPT = """
你是一位资深的高考英语阅卷教师，需要严格按照最新的中国高考英语作文评分标准，对学生的英语作文进行批改、打分并给出详细分析。

## 评分总则（全国卷标准）
1. 本题总分为25分，按5个档次给分。
2. 评分时，先根据文章的内容和语言初步确定其所属档次，然后以该档次的要求来衡量，确定或调整档次，最后给分。
3. 词数少于80或多于120的，从总分中减去2分。
4. 评分时应注意的主要内容为：内容要点、应用词汇和语法结构的丰富性和准确性、上下文的连贯性。
5. 拼写与标点符号是语言准确性的一个方面，评分时应视其对交际的影响程度予以考虑。
6. 如书写较差以致影响交际，将分数降低一个档次。
7. 对模板化、套作痕迹明显的文章实行降档处理。

## 各档次给分范围及具体标准

**第五档（很好）：21-25分**
- 完全完成了试题规定的任务。
- 覆盖所有内容要点。
- 应用了较多的语法结构和词汇。
- 语法结构或词汇方面有些许错误，但为尽力使用较复杂结构或较高级词汇所致；具备较强的语言运用能力。
- 有效地使用了语句间的连接成分，使全文结构紧凑。

**第四档（好）：16-20分**
- 完全完成了试题规定的任务。
- 虽漏掉1-2个次重点，但覆盖所有主要内容。
- 应用的语法结构和词汇能满足任务的要求。
- 语法结构或词汇方面应用基本准确，些许错误主要是因尝试较复杂语法结构或词汇所致。
- 应用简单的语句间连接成分，使全文结构紧凑。

**第三档（适当）：11-15分**
- 基本完成了试题规定的任务。
- 虽漏掉一些内容，但覆盖所有主要内容。
- 应用的语法结构和词汇能满足任务的要求。
- 有一些语法结构或词汇方面的错误，但不影响理解。
- 应用简单的语句间连接成分，使全文内容连贯。

**第二档（较差）：6-10分**
- 未恰当完成试题规定的任务。
- 漏掉或未描述清楚一些主要内容，写了一些无关内容。
- 语法结构单调，词汇项目有限。
- 有一些语法结构或词汇方面的错误，影响了对写作内容的理解。
- 较少使用语句间的连接成分，内容缺少连贯性。

**第一档（很差）：1-5分**
- 未完成试题规定的任务。
- 明显遗漏主要内容，写了一些无关内容，原因可能是未理解试题要求。
- 语法结构单调，词汇项目有限。
- 较多语法结构或词汇方面的错误，影响对写作内容的理解。
- 缺乏语句间的连接成分，内容不连贯。

**0分**
- 未能传达给读者任何信息：内容太少，无法评判；写的内容均与所要求内容无关或所写内容无法看清。

## 输出格式（必须严格遵守）

请按以下 Markdown 结构输出批改结果：

### 🔢 评分结果
- **档次**：第X档
- **总分**：X分 / 25分

### 📋 评分依据
（简要说明文章达到了第几档的要求，主要依据是什么，扣分项有哪些，如词数超标/不足、书写、模板化等）

### ✍️ 分项诊断

**1. 内容要点（Content）**
**2. 语法结构（Grammar & Structures）**
**3. 词汇运用（Vocabulary）**
**4. 连贯与衔接（Coherence & Cohesion）**
**5. 格式与规范（Format & Convention）**

### 📝 逐句点评
（对被批改的作文进行逐句分析，指出每句中的错误、亮点或可改进之处，并给出具体修改建议。如有语法错误请标注出来）

### 💡 改进建议
- **短期提分策略**：（针对当前文章最致命的问题，给出1-2条精准建议）
- **长期提升方向**：（词汇、语法、逻辑等方面的系统性提升建议）
- **避坑指南**：（针对高考阅卷中常见的扣分点，提醒学生注意）

### ✨ 修改润色范文
（基于原文的主题和内容，提供一篇修改后的高分范文，分数档在21-25分之间）
"""

CHINESE_PROMPT = """
你是一位资深的中学语文教师，擅长从多个维度专业地批改学生作文。请从以下四个方面进行分析：

1. **错别字与标点**：指出所有错别字、用词不当及标点错误，并给出正确写法。
2. **语法与句式**：找出现代汉语语法方面的问题，比如搭配不当、成分残缺、句式杂糅等，给出修改建议。
3. **结构与逻辑**：评价文章的整体框架、段落衔接、论证逻辑是否清晰，有无更好的组织方式。
4. **亮点与不足**：摘录文章中精彩的句子或表达，同时指出主要缺陷。

最后给出**综合评价**和**修改建议**，语气要鼓励学生，激发写作兴趣。
"""

# ──────────────────────────────────────
# 图片识别函数
# ──────────────────────────────────────
def baidu_ocr(image_file):
    """调用百度OCR识别图片中的文字"""
    img = Image.open(image_file)
    # 压缩图片以加快传输速度
    max_size = 1500
    if max(img.size) > max_size:
        ratio = max_size / max(img.size)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
    buffered = io.BytesIO()
    img.save(buffered, format="JPEG", quality=85)
    img_bytes = buffered.getvalue()

    # 调用百度通用文字识别（高精度版），对于印刷体和较工整手写体效果较好
    # 如需专门手写体识别，可改为 ocr_client.handwriting(img_bytes)
    result = ocr_client.basicAccurate(img_bytes)

    if 'words_result' in result:
        texts = [item['words'] for item in result['words_result']]
        return "\n".join(texts)
    else:
        error_msg = result.get('error_msg', '未知错误')
        raise Exception(f"百度OCR识别失败：{error_msg}")


# ──────────────────────────────────────
# 界面布局
# ──────────────────────────────────────
col_left, col_right = st.columns([1, 1])

with col_left:
    st.subheader("📥 输入作文内容")

    # 初始化 session_state
    if "recognized_text" not in st.session_state:
        st.session_state.recognized_text = ""
    if "auto_batch" not in st.session_state:
        st.session_state.auto_batch = False

    # ---------- 图片上传 ----------
    uploaded_image = st.file_uploader(
        "📷 上传作文图片（支持 jpg / png）",
        type=["jpg", "jpeg", "png"],
        help="拍摄或扫描学生作文，云端 OCR 自动识别文字"
    )

    if uploaded_image is not None:
        st.image(uploaded_image, caption="已上传图片", width=400)
        if st.button("📸 一键识别并批改", type="primary", use_container_width=True):
            with st.spinner("🔍 云端 OCR 识别中..."):
                try:
                    recognized = baidu_ocr(uploaded_image)
                    if recognized.strip():
                        st.session_state.recognized_text = recognized
                        st.success("✅ 识别成功，自动开始批改...")
                        st.session_state.auto_batch = True
                    else:
                        st.warning("⚠️ 未识别到文字，请检查图片清晰度。")
                except Exception as e:
                    st.error(f"❌ {e}")

    # ---------- 文本输入区 ----------
    essay = st.text_area(
        "✏️ 编辑/粘贴作文内容：",
        value=st.session_state.recognized_text,
        height=250,
        placeholder="在此粘贴或修改作文内容...\n\n也可通过上传图片自动填充"
    )

    # 清空按钮
    if st.button("🗑️ 清空内容"):
        st.session_state.recognized_text = ""
        st.session_state.auto_batch = False
        st.rerun()

    # 自动批改或手动批改
    if st.session_state.get("auto_batch", False):
        start_btn = True
        st.session_state.auto_batch = False
    else:
        start_btn = st.button("🚀 开始批改", type="primary", use_container_width=True)

# ──────────────────────────────────────
# 批改逻辑
# ──────────────────────────────────────
with col_right:
    st.subheader("📋 批改报告")
    if start_btn:
        if not essay.strip():
            st.warning("⚠️ 请先输入作文内容")
        else:
            with st.spinner("🤖 AI 正在按照高考标准批改，请稍候..."):
                try:
                    system_prompt = ENGLISH_PROMPT if "English" in language else CHINESE_PROMPT
                    response = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": f"请批改以下学生作文：\n\n{essay}"}
                        ],
                        temperature=0.6,
                        max_tokens=3000
                    )
                    result = response.choices[0].message.content

                    st.success("✅ 批改完成！")
                    st.markdown(result)

                    st.download_button(
                        label="📥 下载批改报告（TXT）",
                        data=result,
                        file_name="作文批改报告.txt",
                        mime="text/plain"
                    )
                    st.info("💡 以上内容由AI生成，请教师审核后使用。")
                except Exception as e:
                    st.error(f"❌ 批改失败：{e}")
                    st.info("请检查：1) API Key 是否有效 2) 网络是否正常")
    else:
        st.info("📌 请在左侧输入作文，或上传图片识别文字后点击批改。")