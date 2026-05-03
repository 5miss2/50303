import requests
import json

base_url = 'http://127.0.0.1:5001'

print('=== 测试后端 API ===')

# 测试首页
print('\n1. 测试首页...')
try:
    r = requests.get(f'{base_url}/', timeout=5)
    print(f'   状态码: {r.status_code}')
    print(f'   响应内容: {r.text[:200]}')
    try:
        print(f'   JSON响应: {r.json()}')
    except:
        pass
except Exception as e:
    print(f'   错误: {e}')

# 测试船员列表
print('\n2. 测试船员列表 API...')
try:
    r = requests.get(f'{base_url}/api/crew/', timeout=5)
    print(f'   状态码: {r.status_code}')
    if r.status_code == 200:
        try:
            data = r.json()
            print(f'   船员总数: {data.get("total", 0)}')
            crews = data.get("crews", [])
            for c in crews:
                print(f'     - {c.get("name")} ({c.get("crew_number")}) - 已核实: {c.get("is_verified")}')
        except Exception as e:
            print(f'   解析错误: {e}')
            print(f'   响应: {r.text[:300]}')
    else:
        print(f'   响应: {r.text}')
except Exception as e:
    print(f'   错误: {e}')

# 测试船员统计
print('\n3. 测试船员统计 API...')
try:
    r = requests.get(f'{base_url}/api/crew/statistics', timeout=5)
    print(f'   状态码: {r.status_code}')
    if r.status_code == 200:
        print(f'   响应: {r.json()}')
    else:
        print(f'   响应: {r.text}')
except Exception as e:
    print(f'   错误: {e}')

print('\n=== 测试完成 ===')
