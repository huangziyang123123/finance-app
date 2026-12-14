import requests

def get_ai_advice(consumption_data, style="毒舌犀利"):
    """
    调用大模型 API 生成财务建议
    """
    # =========本地测试这里粘贴你的密钥=========
    api_key = "2fd7bd1edcef4a76923c275616feefcc.Os7bWUJgzBeSKIkH"

    if "请在这里填入您的API-key" in api_key:
        return "⚠️ 提示：请先在 ai_helper.py 中填入你的智谱 API Key 才能使用智能点评功能哦！"

    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    prompt = f"你是一个经验丰富的{style}的理财顾问。以下是大学生消费数据：{consumption_data}。请用一段字数在300字左右的话总结并点评，要求提及消费数据里的统计和分类结果，并贴合大学生的生活，语言生动，使用口语化的语言。注意输出对象是单个用户。"

    data = {
        "model": "glm-4-flash",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        result_data = response.json()
        choices_list = result_data["choices"]
        first_choice = choices_list[0]
        message_dict = first_choice["message"]
        ai_reply = message_dict["content"]
        return ai_reply
    except Exception as e:
        return f"哎呀，AI 顾问开小差了，请检查你的网络或 API Key 是否正确哦！\n错误详情：{str(e)}"
