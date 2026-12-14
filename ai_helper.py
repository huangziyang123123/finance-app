import requests

def get_ai_advice(consumption_data, style="毒舌犀利", api_key=""):
    """
    调用大模型 API 生成财务建议
    """
    if not api_key or not str(api_key).strip():
        return "⚠️ 提示：请先在左侧侧边栏填入你的智谱 API Key，再点击生成建议哦！"

    api_key = str(api_key).strip()
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    prompt = (
        f"你是一个经验丰富的{style}的理财顾问。"
        f"以下是大学生消费数据：{consumption_data}。"
        f"请用一段字数在300字左右的话总结并点评，"
        f"要求提及消费数据里的统计和分类结果，并贴合大学生的生活，"
        f"语言生动，使用口语化的语言。注意输出对象是单个用户。"
    )

    data = {
        "model": "glm-4-flash",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        result_data = response.json()

        if "error" in result_data:
            return f"AI 接口返回错误，请检查 API Key 是否有效。详情：{result_data['error']}"

        choices_list = result_data["choices"]
        first_choice = choices_list[0]
        message_dict = first_choice["message"]
        ai_reply = message_dict["content"]
        return ai_reply

    except Exception as e:
        return f"哎呀，AI 顾问开小差了，请检查网络或 API Key 是否正确哦！\n错误详情：{str(e)}"
