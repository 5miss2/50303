from app import create_app

app = create_app()

print('=== 已注册的路由 ===')
for rule in app.url_map.iter_rules():
    print(f'{rule.methods} -> {rule}')

print('\n=== 蓝图信息 ===')
for name, bp in app.blueprints.items():
    print(f'蓝图: {name}, URL前缀: {bp.url_prefix}')
