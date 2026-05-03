from app import create_app
from extensions import db
from models import Vessel, Crew, Berth, User
from datetime import datetime, date
import uuid

def generate_vessel_number():
    return f"VS{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"

def init_database():
    app = create_app()
    with app.app_context():
        print('创建数据库表...')
        db.create_all()
        print('数据库表创建完成！')
        
        print('插入示例数据...')
        
        if Vessel.query.count() == 0:
            vessels = [
                Vessel(
                    vessel_number='VS2024001',
                    vessel_name='渔舟一号',
                    owner_name='张三',
                    owner_id_card='110101198001011234',
                    contact_phone='13800138001',
                    vessel_type='拖网渔船',
                    length=25.5,
                    width=5.2,
                    tonnage=80.0,
                    horsepower=300.0,
                    registration_date=date(2020, 1, 15),
                    expiration_date=date(2025, 1, 15),
                    status='active'
                ),
                Vessel(
                    vessel_number='VS2024002',
                    vessel_name='渔舟二号',
                    owner_name='李四',
                    owner_id_card='110101198202022345',
                    contact_phone='13800138002',
                    vessel_type='围网渔船',
                    length=30.0,
                    width=6.0,
                    tonnage=120.0,
                    horsepower=450.0,
                    registration_date=date(2021, 3, 20),
                    expiration_date=date(2026, 3, 20),
                    status='active'
                ),
                Vessel(
                    vessel_number='VS2024003',
                    vessel_name='渔舟三号',
                    owner_name='王五',
                    owner_id_card='110101198503033456',
                    contact_phone='13800138003',
                    vessel_type='刺网渔船',
                    length=18.0,
                    width=4.0,
                    tonnage=45.0,
                    horsepower=150.0,
                    registration_date=date(2019, 6, 10),
                    expiration_date=date(2024, 6, 10),
                    status='active'
                )
            ]
            db.session.add_all(vessels)
            print('渔船数据插入完成！')
        
        if Crew.query.count() == 0:
            crews = [
                Crew(
                    vessel_id=1,
                    name='张船长',
                    id_card='110101197501010001',
                    crew_number='CR001',
                    position='船长',
                    phone='13900139001',
                    certificate_number='CZ2019001',
                    certificate_validity=date(2025, 12, 31),
                    status='active',
                    is_verified=True
                ),
                Crew(
                    vessel_id=1,
                    name='王大副',
                    id_card='110101197802020002',
                    crew_number='CR002',
                    position='大副',
                    phone='13900139002',
                    certificate_number='CZ2019002',
                    certificate_validity=date(2025, 12, 31),
                    status='active',
                    is_verified=True
                ),
                Crew(
                    vessel_id=2,
                    name='李船长',
                    id_card='110101197603030003',
                    crew_number='CR003',
                    position='船长',
                    phone='13900139003',
                    certificate_number='CZ2019003',
                    certificate_validity=date(2026, 6, 30),
                    status='active',
                    is_verified=False
                )
            ]
            db.session.add_all(crews)
            print('船员数据插入完成！')
        
        if Berth.query.count() == 0:
            berths = [
                Berth(
                    berth_number='A01',
                    berth_name='A区1号泊位',
                    location='东港A区',
                    length=50.0,
                    width=10.0,
                    max_tonnage=200.0,
                    status='available'
                ),
                Berth(
                    berth_number='A02',
                    berth_name='A区2号泊位',
                    location='东港A区',
                    length=50.0,
                    width=10.0,
                    max_tonnage=200.0,
                    status='available'
                ),
                Berth(
                    berth_number='B01',
                    berth_name='B区1号泊位',
                    location='西港B区',
                    length=40.0,
                    width=8.0,
                    max_tonnage=150.0,
                    status='available'
                ),
                Berth(
                    berth_number='B02',
                    berth_name='B区2号泊位',
                    location='西港B区',
                    length=40.0,
                    width=8.0,
                    max_tonnage=150.0,
                    status='available'
                ),
                Berth(
                    berth_number='C01',
                    berth_name='C区1号泊位',
                    location='南港C区',
                    length=30.0,
                    width=6.0,
                    max_tonnage=100.0,
                    status='maintenance'
                )
            ]
            db.session.add_all(berths)
            print('泊位数据插入完成！')
        
        db.session.commit()
        print('所有数据插入完成！')
        print('\n数据库初始化完成！')
        print('您可以运行 python app.py 启动后端服务')

if __name__ == '__main__':
    init_database()
