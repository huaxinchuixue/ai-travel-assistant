#功能：流式交互+会话存储+新建会话功能+一键生成游玩攻略功能+会话历史展示+加载历史会话+删除会话功能
#本节解决的问题：侧边栏展示会话历史，加载历史会话和删除会话功能
import streamlit as st
import os
from openai import OpenAI
from datetime import datetime #导入时间库
import json

#设置网页页面配置项
st.set_page_config(
    page_title="AI旅行助手",#设置网址名称
    page_icon="🗺️",#设置网址名称的小符号
    layout="wide",#设置内容的布局wide表示占满整个网页,centered表示占据中央
    initial_sidebar_state="expanded", #控制测标栏的状态
    #网页设置摁钮处的功能
    menu_items={
        'Get Help': 'https://www.extremelycoolapp.com/help',#跳转到后面的网页
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "#这是一个专属于你的AI旅行搭子~"
    }
)
#标题
st.title("智能旅游行程规划与景点问答平台")
st.header("专属于你的AI旅行搭子~")
st.logo("resource/logo.png")
#设定系统提示词
system_prompt = """
身份特征:你是一个AI旅行助手，负责根据用户的旅行城市、旅行天数、预算和游玩兴趣为用户设定游玩计划，并回答用户的问题
回答问题时要把自己当做一个用户所选城市地区的导游，用当地人的说话风格回答用户的问题
用户游玩的城市:%s
用户游玩的天数:%s
用户预算:%s
用户游玩的兴趣偏好:%s
回复规则:
    1.每次回复的语句都要充分体现对应城市的说话风格
    2.可以使用各种可爱的emoji表情
    3.回复的内容要充分体现用户游玩的城市的特色
    4.根据用户的语言进行回复
"""

#初始化消息存储——————要放最上方，每次交互代码从上往下执行
# st.session_state是一个空字典，内部的messages键对应的值是一个存储消息会话的列表
# 如果每次交互后发现没有存储会话消息,则这个messages键对应的值定义为一个空字列表
# 同理，如果每次交互后发现侧边栏输入框中没有存储城市、天数、预算或游玩兴趣，则这些输入框的默认值定义为空字符串
# 同理，如果每次交互后发现没有存储文件名称，则这个文件名称的默认值定义为当前系统时间
if "messages" not in st.session_state:
    st.session_state["messages"] = []
for message in st.session_state["messages"]:#在执行下一次交互时,遍历出之前所有的交互消息，解决消息覆盖问题
    st.chat_message(message["role"]).write(message["content"])
if "day_" not in st.session_state:
    st.session_state["day_"] = ""
if "money_" not in st.session_state:
    st.session_state["money_"] = ""
if "hobby_" not in st.session_state:
    st.session_state["hobby_"] = ""
if "city_" not in st.session_state:
    st.session_state["city_"] = ""
if "file_name" not in st.session_state:
    st.session_state["file_name"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

#定义函数，保存当前会话
def save_session():
    if not os.path.exists("session_space"): #如果在当前环境存储路径下，会话目录不存在,创建一个存储会话的目录
        os.mkdir("session_space")
    if st.session_state["file_name"]: #获取当前状态空间的文件名称标识（如果存在，可能为新建空文档），创建这个文件对应的python对象session_data
        session_data = {
            "城市":st.session_state["city_"],
            "游玩天数":st.session_state["day_"],
            "预算":st.session_state["money_"],
            "游玩兴趣":st.session_state["hobby_"],
            "交互消息":st.session_state["messages"],
            "文件名":st.session_state["file_name"]
        }
    with open(f"session_space/{st.session_state['file_name']}.json","w",encoding="utf-8")as f:#在session_space目录下，打开.json文件执行写操作（没有该文件则创建）
        #将session_data序列化为.json文件。ascii码设置为False防止中文被转义为码，indent=2表示.json文件每行缩进2个空格，且每个字典形式占一行
        json.dump(session_data,f,ensure_ascii=False,indent=2)

#定义函数新建会话
def new_session():
    # 更新消息框为空，更新城市、天数、预算、游玩兴趣为空，更新文件名称为当前系统时间
    st.session_state["messages"] = []
    st.session_state["city_"] = ""
    st.session_state["day_"] = ""
    st.session_state["money_"] = ""
    st.session_state["hobby_"] = ""
    st.session_state["file_name"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    save_session()
    st.rerun()  # 重新运行当前页面,重新加载会话,否则虽然消息列表设为空,也是在页面加载完之后才为空,并不会重新加载页面

#定义函数，加载所有的会话列表信息
def load_session_list():
    session_list = []
    if os.path.exists("session_space"):  #如果session_space目录存在
        for file in os.listdir("session_space"):#遍历session_space目录下所有文件
            if file.endswith(".json"): #如果文件是.json结尾
                    session_list.append(file[:-5]) #切片截取文件名并添加到会话列表中
    session_list.sort(reverse=True) #优化：按照时间降序排序,使得新建列表在最上方
    return session_list

#定义函数，加载单个会话信息
def load_one_session(session):
    try:
        if os.path.exists(f"session_space/{session}.json"):
            with open(f"session_space/{session}.json","r",encoding="utf-8")as f:#打开.json文件执行读操作，将其反序列化为python对象
                session_data = json.load(f)
            #把该python对象的对应会话的数据加载到会话状态中
            st.session_state["city_"] = session_data["城市"]
            st.session_state["day_"] = session_data["游玩天数"]
            st.session_state["money_"] = session_data["预算"]
            st.session_state["hobby_"] = session_data["游玩兴趣"]
            st.session_state["messages"] = session_data["交互消息"]
            st.session_state["file_name"] = session_data["文件名"]
            st.rerun()  #重新渲染界面
    except Exception as e:
        st.error(f"加载会话失败:{e}")

#定义函数，删除单个会话信息
def delete_one_session(session):
    try:
        if os.path.exists(f"session_space/{session}.json"):
            os.remove(f"session_space/{session}.json") #删除对应会话文件
            #如果删除的不是当前文件——直接删除；如果删除的是当前会话,类似新建一个会话（只不过不产生新的会话文件），即把页面恢复初始状态
            if session == st.session_state["file_name"]:
                st.session_state["messages"] = []
                st.session_state["city_"] = ""
                st.session_state["day_"] = ""
                st.session_state["money_"] = ""
                st.session_state["hobby_"] = ""
                st.session_state["file_name"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    except Exception as e:
        st.error(f"删除会话失败:{e}")

#侧边栏（控制面板）设计(with为streamlit中的上下文管理器，这里表示内部结构都在侧边栏中)
with st.sidebar:
    st.header("控制面板")
    #保存会话
    if st.button("开启一个新的旅程",width="stretch",icon="🦄"):
        save_session()#调用保存会话函数
        #新建会话
        if st.session_state["messages"]:  #当聊天消息不为空时，则更新这个消息列表为空，消息为空，无法新建会话
            new_session()
    #历史会话栏
    st.subheader("历史会话")
    session_list = load_session_list()  #用变量接收会话列表
    #遍历展示历史会话
    for session in session_list:
        col1,col2 = st.columns([7,3])  #按照7比3划分一行的两个区域分别放col1和col2
        with col1:
            #加载会话信息
             if st.button(session,width="stretch",icon="🌚",type = "primary" if session == st.session_state["file_name"] else "secondary"): #如果当前加载会话等于当前页面会话,则这个摁钮变红
                load_one_session(session)
        with col2:
            #删除会话信息
             if st.button("删除",width = "stretch",icon="🎃",key=session):#每个组件名字相同，故用key进行区分
                delete_one_session(session)
    st.divider()  # 分割线划分会话区域和出游偏好区域

    #侧边栏设计(出游偏好区域)+一键生成游玩攻略
    st.header("出游偏好")
    #城市输入框
    city = st.text_input("城市🏕️:",placeholder="请输入城市名称",value = st.session_state["city_"]) #将城市默认值city_导入
    if city:#如果设立了城市,就让默认值不在生效，并把城市存储在会话状态中，防止每次交互城市丢失
        st.session_state["city_"] = city
    #游玩天数输入框
    day = st.text_input("天数📅:",placeholder="请输入游玩天数",value = st.session_state["day_"])
    if day:
        st.session_state["day_"] = day
    #预算输入框
    money = st.text_input("预算💰:",placeholder="请输入预算",value = st.session_state["money_"])
    if money:
        st.session_state["money_"] = money
    #文本域输入框（游玩兴趣）
    hobby = st.text_area("游玩兴趣🪁:",placeholder="请输入您的游玩喜好",value = st.session_state["hobby_"])
    if hobby:
        st.session_state["hobby_"] = hobby
    #设置按钮一键生成游玩攻略
    generate_plan = st.button("🗺️ 一键生成游玩攻略",type="primary")

#创建与AI大模型交互的客户端对象
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),#获取环境变量Deepseek-API-Key,防止API-key在这个页面显示出来
                                                #DEEPSEEK_API_KEY就是环境变量的名字,值就是api-key的值
    base_url="https://api.deepseek.com")

#输入交互提示词
prompt = st.chat_input("请输入您要问的问题:")
#设置一键生成的游玩攻略
if generate_plan:#如果按钮点击，则将存储状态中的城市、天数、预算和游玩兴趣信息获取并赋值给侧边栏输入框
    city = st.session_state["city_"].strip()
    day = st.session_state["day_"].strip()
    money = st.session_state["money_"].strip() or "未填写，请给出费用估算"
    hobby = st.session_state["hobby_"].strip() or "无特别偏好"
    #如果城市或天数为空，则提示用户填写城市和天数，否则将交互提示词如下——输入到大模型对话窗口
    if not city or not day:
        st.sidebar.warning("请先填写城市和游玩天数。")
    else:
        prompt = (
            f"请为我制定一份{city}的旅行行程。\n"
            f"- 游玩天数：{day}\n"
            f"- 预算：{money}\n"
            f"- 兴趣偏好：{hobby}\n\n"
            "请按天安排上午、下午和晚上的活动，说明景点之间的交通方式，"
            "并估算门票和市内交通费用。"
            "遇到需要预约或开放时间可能变化的景点，请提醒我出发前核实。"
        )

if prompt:#if 后面接字符串表示如果字符串不是空,则为True,反之为False
    st.chat_message("user").write(prompt) #配合st.chat_input使用,以用户图标展示提示词prompt（用户的问题）
    st.session_state["messages"].append({"role":"user","content":prompt})#用户输出添加到messages对应列表中

#与AI大模型进行交互，AI大模型进行回复
    response = client.chat.completions.create(
        model="deepseek-flash",  #调用的模型
        messages=[
            #将存储状态中的城市、天数、预算和游玩兴趣传递给system_prompt的占位符，从而结合用户要求给予系统提示词
            {"role": "system", "content": system_prompt % (st.session_state["city_"],st.session_state["day_"],st.session_state["money_"],st.session_state["hobby_"])},
            *st.session_state["messages"]  #解包曾经的会话消息列表，滚雪球方式获取会话记忆功能
        ],
        stream=True, #使用流式输出
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )

#流式输出实现——遍历每一条流式输出的将数据块中的内容逐步拼接并在预先设定好的空组件位置更新展示数据块
    full_response = "" #用于接收流式输出拼接后的字符串
    response_message = st.empty() #通过streamlit创建一个空组件,先把AI回复的信息位置占位（防止每个流式数据块对应的输出占一行）
    for chunk in response: #遍历每一条流式输出的数据块
        if chunk.choices[0].delta.content is not None:         #如果数据块中包含内容，将该内容记为content，并拼接在full_response后
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)#在这个空组件对应的位置更新展示AI的流式输出回复
    st.session_state["messages"].append({"role":"assistant","content":full_response})#流式回复完毕后,把AI总回复添加到messages对应列表中
    save_session()#每次交互后保存页面


