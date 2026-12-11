**python基础语法**

*self*：实例方法的第一个参数，代表调用该方法的对象本身，用户访问对象内部的属性
```class Employee:```
      ```def clock_in(self):```
            ```print(f"员工{self.name}打卡成功，年龄是{self.age}岁")```
*@staticmethod*:静态方法,不需要self，无法访问对象属性，适合纯工具函数(如时间格化)
*数据结构：*
    ***dict.get('key',default)防止KeyError报错
    ***list[-1]取倒数第一个元素
    ***list.sort()原地排序
*切片*：token[:20] 截取前20位
*REST端点*：后端暴露给前端具体的url地址
    ***接口特点；用url代表资源(比如/users代表用户、/whitelist代表白名单)、用http方法代表动作(get、post、put/patch、delete)



**pytest知识点速记**

*fixture机制*：
    ***依赖注入(将前置条件写为fixture，测试用例通过参数即可调用)、
    ***作用域(scope="session:使整个会话只执行一次登录)
    ***yield与后置清理：yield之前的代码是前置，yield后面的代码是后置清理，避免脏数据
*@pytest.mark.parametrize*:传入一个列表，生成多条测试用例
*yaml文件*：将硬编码的账号、测试数据抽离到yaml文件中，读取后配合参数化使用，实现改数据不改代码
*conftest.py*:pytest的全局共享目录，存放全局Fixture和Hook函数，无需import自动生效
*pytest.ini*:全局配置文件，可设置命令行参数，自定义变量(需在conftest.py的parser.addini注册)
*Allure装饰器*:@allure.title重命名用例；with allure.step("步骤")


**mock挡板与异常注入：**
*mock*：环境控制,不依赖后端接口，通过伪造数据让测试代码强行跑通
*unittest.mock与responses*：
    ***patch：临时替换代码中的对象
    ***responses库：专门拦截responses的http请求，直接返回预设的json数据
    ***异常注入：利用mock伪造status=500或timeout，测试系统在极端环境下的健壮性(防崩溃)


**CI/CD持续集成：**

**系统与底层编码常识**
*GBK*：Windows中文系统默认编码，只支持中英文
*UTF-8*：全球通用编码，支持所有字符
*乱码崩溃修复*：
    在python代码首行强制设置sys.stout=io.TextIOWrapper(sys.stout.buffer,encoding='utf-8')或者全部采用英文输出


**web开发核心**
*Flask*：基于python的轻量级"web框架"
    *render_template_string*:把纯文本变成浏览器网页
    *request*：收入浏览器提交的表单或参数
    *jsonify*：前后端沟通的方式是json,jsonify负责把python字典打包成标准的json给前端
    *send_from_directory*:当浏览器需要某些文件,负责找文件
*路由(route):*
  首页路由(前端入口窗口)：
    ```@app.route('/)```
    ```def index():```
       ```return render_template_string(HTML_TEMPLATE)```
    ·含义：当用户访问http://127.0.0.1:5000/，走这个窗口
    ·动作：装饰器@app.route('/)把URL绑定到下面的index()函数
    ·作用：执行index()函数,把网页直接展示给用户

  触发测试的路由(后台干活窗口)
    ```@app.route('/api/run',methods=['POST'])```
    ```def run_test()```
       ```subprocess.run("pytest --alluredir=./allure-results", shell=True)```
       ```return jsonify({"status":"success"})```
    ·含义：当用户点击网页上的按钮时，前端js会向http://127.0.0.1:5000/api/run发一个请求
    ·methods=['POST']:只能接收POST(提交数据)的指令
    ·作用：run_test函数开始执行，去后台调用系统命令跑pytest,跑完用jsonify告诉前端
    ·为什么用两个窗口：前后端分离(显示界面的代码html和后端代码python互不干扰)
    ·subprocess：让python脚本能在cmd/terminal中敲命令   subprocess.run(命令,参数)
         shell=True：在Windows下,python把这条字符串交给系统的cmd.exe执行
         capture_output=True:把命令执行后输出的文字存到python变量里
         text=True:把输出的字节流变成普通字符


**SQLite数据库模块**
*定义初始化数据化模块：*
     ```import sqlite3```     导入sqlit3数据库
     ```def init_db():```     定义初始化数据库的函数
        ```conn=sqlite3.connect('test_records.db')```   连接或创建一个名为test_records.db的数据库文件
        ```cursor=conn.cursor()```      创建一个游标对象,用于执行SQL语句
        ```cursor.execute(''' ```        执行SQL语句,如果history表不存在，就创建它
            ```CREATE TABLE IF NOT EXISTS history(```
                ```id INTRGER PRIMARY KEY AUTOINCREMENT,```     包含三个字段：自增主键id
                ```exec_time TEXT,```                           执行时间exec_time
                ```module TEXT,```                              模块名module
                ```status TEXT```                               状态status
            ```)''')```  
        ```conn.commit()```          提交事务(把改动保存文件)
        ```conn.close()```           关闭数据库连接,释放资源
     ```init_db()```                 在falsk启用前，调用这个函数

        

