import pytest
import requests
import allure
import responses

@allure.title("模拟登录接口返回数据mock")
@responses.activate      #核心装饰器,开始拦截结界
def test_mock_login(base_url,test_account):
    login_url=f"{base_url}/api/dreame-auth/oauth/token"
    LOGIN_PARAMS={
        "username":test_account["username"],
        "password":test_account["password"],
        "grant_type": "password",
        "scope": "all",
        "type":"account",
        "login_system":"management_system",
        "signtype":"pk"
    }

    # 模拟登录接口返回数据
    mock_response_data={
        "access_token": "mocked_access_token",
        "token_type": "bearer",
        "expires_in": 3600,
        "scope": "all"
    }
    responses.add(responses.POST, login_url, json=mock_response_data, status=200)

    # 发送登录请求
    response=requests.post(login_url,params=LOGIN_PARAMS,proxies={"http": None, "https": None})
    result=response.json()

    # 验证返回数据是否为模拟数据
    assert response.status_code==200,"HTTP状态码不是200"
    assert result['access_token']=="mocked_access_token","access_token不匹配"
    print(f"模拟登录成功，获取到access_token: {result['access_token']}")