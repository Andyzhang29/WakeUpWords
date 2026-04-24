import json
import wave
from vosk import Model, KaldiRecognizer

# ---------- 配置 ----------
# 唤醒词字典
WAKEUP_WORDS = {
    "cn": "你好",  # 中文唤醒词（全部小写）
    "en": "hello"  # 英文唤醒词（全部小写）
}
# 模型文件夹路径
MODEL_CN_PATH = "vosk-model-small-cn-0.22"  # 中文模型路径
MODEL_EN_PATH = "vosk-model-small-en-us-0.15"  # 英文模型路径


# -------------------------

def recognize_with_model(audio_file, model_path, language):
    """
    使用指定模型识别音频，返回识别出的文本（小写，去除首尾空格）
    language: 'cn' 或 'en'，仅用于提示
    """
    try:
        model = Model(model_path)
    except Exception as e:
        print(f"[{language}] 模型加载失败: {model_path}")
        return ""

    wf = wave.open(audio_file, "rb")

    # 检查音频格式是否正确
    if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
        print(f"错误：音频文件 {audio_file} 必须为 16kHz, 单声道, 16-bit PCM 格式")
        print(f"目前文件采样率：{wf.getframerate()}，声道数：{wf.getnchannels()}, 格式：{wf.getsampwidth()}")
        return ""

    rec = KaldiRecognizer(model, wf.getframerate())
    full_text = ""

    # 分块读取并识别音频数据
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            full_text += result.get("text", "")
        # else:
        #     print("Partial:", json.loads(rec.PartialResult()))

    # print(full_text)

    # 获取最终识别结果
    final_result = json.loads(rec.FinalResult())
    full_text += final_result.get("text", "")
    # print(full_text)
    wf.close()
    return full_text.strip().lower()


def detect_wakewords(audio_file):
    """
    检测音频文件中是否包含任一唤醒词
    返回: (是否触发, 触发语言, 识别文本详情)
    """
    results = {}

    # 中文识别
    text_cn = recognize_with_model(audio_file, MODEL_CN_PATH, "cn")
    results["cn"] = text_cn

    # 英文识别
    text_en = recognize_with_model(audio_file, MODEL_EN_PATH, "en")
    results["en"] = text_en

    # 检查唤醒词
    if WAKEUP_WORDS["cn"] in results["cn"]:
        return True, "cn", results
    if WAKEUP_WORDS["en"] in results["en"]:
        return True, "en", results
    return False, None, results


def detect_file(audio_file):
    audio_path = audio_file  # 替换为你的音频文件路径
    try:
        triggered, lang, texts = detect_wakewords(audio_path)
    except FileNotFoundError:
        print(f"文件 {audio_file} 未找到")
        return

    print("中文识别结果:", texts["cn"])
    print("英文识别结果:", texts["en"])

    if triggered:
        print(f"✅ 包含唤醒词（{lang.upper()}）：{WAKEUP_WORDS[lang]}")
    else:
        print("❌ 不包含任何唤醒词")