import requests
import streamlit as st

def get_ai_advice(consumption_data, style="毒舌犀利"):
    """
    调用大模型 API 生成财务建议
    """
    # 从Streamlit Secrets读取密钥（线上后台、本地secrets.toml都兼容）
    try:
        api_key = st.secrets["ZHIPU_API_KEY"]
    except KeyError:
        return "⚠️ 提示：请在Streamlit Secrets配置 ZHIPU_API_KEY 智谱密钥！"

    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}"
    }
    
    prompt = f"你是一个经验丰富的{style}的理财顾问。以下是大学生消费数据：{consumption_data}。请用一段字数在300字左右的话总结并点评，要求提及消费数据里的统计和分类结果，并贴合大学生的生活，语言生动，使用口语化的语言.注意输出对象是单个用户。"
    
    data = {
        "model": "glm-4-flash",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    # 开始是请求与解析
    try:
        # 1. 对服务器发送请求
        response = requests.post(url, headers=headers, json=data)
        
        # 2. 把服务器返回的结果，转换成 Python 能看懂的字典（dict）格式
        result_data = response.json()
        
        # 3. 把 AI 说的话提取出来
        choices_list = result_data["choices"] # 第一层：获取所有结果
        first_choice = choices_list[0]        # 第二层：拿第一个结果
        message_dict = first_choice["message"]# 第三层：找到对话内容
        ai_reply = message_dict["content"]    # 第四层：拿到最终的纯文本
        
        # 4. 把 AI 的回复交还给主程序
        return ai_reply
        
    except Exception as e:
        # 如果断网了、或者 API Key 填错了，则会这样报错
        return "哎呀，AI 顾问开小差了，请检查你的网络或 API Key 是否正确哦！"
