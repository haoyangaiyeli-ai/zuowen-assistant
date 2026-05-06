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

BAIDU_APP_ID = st.secrets["BAIDU_APP_ID"]
BAIDU_API_KEY = st.secrets["BAIDU_API_KEY"]
BAIDU_SECRET_KEY = st.secrets["BAIDU_SECRET_KEY"]
ocr_client = AipOcr(BAIDU_APP_ID, BAIDU_API_KEY, BAIDU_SECRET_KEY)

# ──────────────────────────────────────
# 页面设置
# ──────────────────────────────────────
st.set_page_config(page_title="作文批改助手", page_icon="📝", layout="wide")
st.title("📝 AI 作文批改助手")
st.caption("单篇智能批改 · 批量统计报告 · 高分范文生成")

# ──────────────────────────────────────
# 侧边栏
# ──────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 设置")
    language = st.radio("选择作文语言：", ["🇨🇳 中文", "🇬🇧 English"], horizontal=False)
    st.divider()
    st.markdown("**重要声明**\nAI 生成内容仅供参考，最终评价请由教师审核把关。")

# ──────────────────────────────────────
# 系统提示词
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
- 完全完成了试题规定的任务。覆盖所有内容要点。应用了较多的语法结构和词汇。语法结构或词汇方面有些许错误，但为尽力使用较复杂结构或较高级词汇所致；具备较强的语言运用能力。有效地使用了语句间的连接成分，使全文结构紧凑。

**第四档（好）：16-20分**
- 完全完成了试题规定的任务。虽漏掉1-2个次重点，但覆盖所有主要内容。应用的语法结构和词汇能满足任务的要求。语法结构或词汇方面应用基本准确，些许错误主要是因尝试较复杂语法结构或词汇所致。应用简单的语句间连接成分，使全文结构紧凑。

**第三档（适当）：11-15分**
- 基本完成了试题规定的任务。虽漏掉一些内容，但覆盖所有主要内容。应用的语法结构和词汇能满足任务的要求。有一些语法结构或词汇方面的错误，但不影响理解。应用简单的语句间连接成分，使全文内容连贯。

**第二档（较差）：6-10分**
- 未恰当完成试题规定的任务。漏掉或未描述清楚一些主要内容，写了一些无关内容。语法结构单调，词汇项目有限。有一些语法结构或词汇方面的错误，影响了对写作内容的理解。较少使用语句间的连接成分，内容缺少连贯性。

**第一档（很差）：1-5分**
- 未完成试题规定的任务。明显遗漏主要内容，写了一些无关内容。语法结构单调，词汇项目有限。较多语法结构或词汇方面的错误，影响对写作内容的理解。缺乏语句间的连接成分，内容不连贯。

**0分**
- 未能传达给读者任何信息：内容太少，无法评判；写的内容均与所要求内容无关或所写内容无法看清。

## 输出格式（必须严格遵守）
请按以下 Markdown 结构输出批改结果：

### 🔢 评分结果
- **档次**：第X档
- **总分**：X分 / 25分

### 📋 评分依据
（简要说明文章达到了第几档的要求，主要依据是什么，扣分项有哪些）

### ✍️ 分项诊断
1. **内容要点（Content）**
2. **语法结构（Grammar & Structures）**
3. **词汇运用（Vocabulary）**
4. **连贯与衔接（Coherence & Cohesion）**
5. **格式与规范（Format & Convention）**

### 📝 逐句点评
（逐句分析，指出错误、亮点及修改建议，语法错误需标注）

### 💡 改进建议
- **短期提分策略**
- **长期提升方向**
- **避坑指南**

### ✨ 修改润色范文
（基于原文主题提供一篇21-25分水准的高分范文）
"""

CHINESE_PROMPT = """
你是一位资深的中学语文教师，擅长从多个维度专业地批改学生作文。请从以下四个方面进行分析：
1. **错别字与标点**
2. **语法与句式**
3. **结构与逻辑**
4. **亮点与不足**
最后给出**综合评价**和**修改建议**，语气要鼓励学生，激发写作兴趣。
"""

BATCH_ANALYSIS_PROMPT = """
你是一位资深的高中英语教研组长。你的任务是根据提供的一组学生作文批改结果，生成一份班级作文统计报告和一篇高分范文。

## 输入格式
用户会粘贴多篇作文的批改结果，每篇之间用“---”分隔。每个批改结果中都包含“🔢 评分结果”部分的分数和“✍️ 分项诊断”等内容。

## 任务要求
请仔细阅读所有材料，然后生成以下两部分内容：

### 📊 班级作文统计报告
1.  **整体情况**：计算班级平均分（保留一位小数）、最高分、最低分。
2.  **分数段分布**：统计21-25分、16-20分、11-15分、6-10分、1-5分各段的人数，并用简单的文本柱状图（如 ██████）可视化。
3.  **各维度平均得分率**：估算内容、语法、词汇、连贯、格式五个维度的班级平均得分率（百分比）。
4.  **共性错误 Top 3**：总结全班出现频率最高的3个具体错误（如：Although...but...连用），并给出针对性教学建议。
5.  **高频错误单词 Top 5**：统计拼写错误最多的5个单词。

### ✨ 高分范文生成
1.  **范文原稿**：找出得分最高的一篇作文的原文。
2.  **AI润色范文**：在保持原文主题和核心思想的基础上，全面优化语言、句式、逻辑和思想深度，使其达到满分（25分）标准。在润色版范文后，简要说明关键改进点。
"""

# ──────────────────────────────────────
# 图片识别函数
# ──────────────────────────────────────
def baidu_ocr(image_file):
    img = Image.open(image_file)
    max_size = 1500
    if max(img.size) > max_size:
        ratio = max_size / max(img.size)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
    buffered = io.BytesIO()
    img.save(buffered, format="JPEG", quality=85)
    img_bytes = buffered.getvalue()
    result = ocr_client.basicAccurate(img_bytes)
    if 'words_result' in result:
        texts = [item['words'] for item in result['words_result']]
        return "\n".join(texts)
    else:
        raise Exception(f"百度OCR识别失败：{result.get('error_msg', '未知错误')}")

# ──────────────────────────────────────
# 页面切换：单篇批改 / 批量分析
# ──────────────────────────────────────
tab1, tab2 = st.tabs(["📄 单篇批改", "📊 批量分析"])

# ==================== 标签页1：单篇批改 ====================
with tab1:
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📥 输入作文内容")
        if "recognized_text" not in st.session_state:
            st.session_state.recognized_text = ""
        if "auto_batch" not in st.session_state:
            st.session_state.auto_batch = False

        uploaded_image = st.file_uploader(
            "📷 上传作文图片（jpg/png）",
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

        essay = st.text_area(
            "✏️ 编辑/粘贴作文内容：",
            value=st.session_state.recognized_text,
            height=250,
            placeholder="在此粘贴或修改作文内容..."
        )

        if st.button("🗑️ 清空内容"):
            st.session_state.recognized_text = ""
            st.session_state.auto_batch = False
            st.rerun()

        if st.session_state.get("auto_batch", False):
            start_btn = True
            st.session_state.auto_batch = False
        else:
            start_btn = st.button("🚀 开始批改", type="primary", use_container_width=True)

    with col_right:
        st.subheader("📋 批改报告")
        if start_btn:
            if not essay.strip():
                st.warning("⚠️ 请先输入作文内容")
            else:
                with st.spinner("🤖 AI 正在按照高考标准批改，请稍候..."):
                    try:
                        if "English" in language:
                            system_prompt = ENGLISH_PROMPT
                        else:
                            system_prompt = CHINESE_PROMPT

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

# ==================== 标签页2：批量分析 ====================
with tab2:
    st.subheader("📊 班级作文统计报告 & 高分范文生成")
    st.markdown("""
    **使用方法：**  
    1. 先在「单篇批改」标签页逐篇批改学生作文，将每篇的完整批改报告保存下来。  
    2. 将所有学生的批改报告粘贴到下方文本框中，每篇之间用 `---` 分隔。  
    3. 点击按钮，AI 将自动生成班级统计报告和高分范文。  
    """)
    
    batch_input = st.text_area(
        "请将所有批改报告粘贴于此（每篇用 --- 分隔）：",
        height=300,
        placeholder="🔢 评分结果：第X档 总分：X分 / 25分\n...\n---\n🔢 评分结果：第X档 总分：X分 / 25分\n..."
    )
    
    if st.button("📈 生成统计报告及范文", type="primary"):
        if not batch_input.strip():
            st.warning("⚠️ 请先粘贴至少两篇批改报告")
        elif "---" not in batch_input:
            st.warning("⚠️ 请务必用 --- 分隔每篇报告")
        else:
            with st.spinner("🤖 AI 正在分析全班数据，生成报告中..."):
                try:
                    report = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=[
                            {"role": "system", "content": BATCH_ANALYSIS_PROMPT},
                            {"role": "user", "content": f"以下是我班本次作文的全部批改结果，请开始分析：\n\n{batch_input}"}
                        ],
                        temperature=0.5,
                        max_tokens=4000
                    )
                    result = report.choices[0].message.content
                    st.success("✅ 报告生成完成！")
                    st.markdown(result)
                    st.download_button(
                        label="📥 下载统计报告（TXT）",
                        data=result,
                        file_name="班级作文统计报告.txt",
                        mime="text/plain"
                    )
                except Exception as e:
                    st.error(f"❌ 生成失败：{e}")
