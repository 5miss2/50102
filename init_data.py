from app import create_app, db
from models import User, Package

app = create_app()

def init_users():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            real_name='系统管理员',
            phone='13800138000',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        print('创建管理员账户: admin / admin123')
    
    nurse = User.query.filter_by(username='nurse').first()
    if not nurse:
        nurse = User(
            username='nurse',
            real_name='张护士',
            phone='13800138001',
            role='nurse'
        )
        nurse.set_password('nurse123')
        db.session.add(nurse)
        print('创建护士账户: nurse / nurse123')
    
    doctor = User.query.filter_by(username='doctor').first()
    if not doctor:
        doctor = User(
            username='doctor',
            real_name='李医生',
            phone='13800138002',
            role='doctor'
        )
        doctor.set_password('doctor123')
        db.session.add(doctor)
        print('创建医生账户: doctor / doctor123')
    
    patient = User.query.filter_by(username='patient').first()
    if not patient:
        patient = User(
            username='patient',
            real_name='王小明',
            phone='13900139000',
            id_card='110101199001011234',
            gender='male',
            age=34,
            role='patient'
        )
        patient.set_password('patient123')
        db.session.add(patient)
        print('创建患者账户: patient / patient123')
    
    db.session.commit()

def init_packages():
    package_count = Package.query.count()
    if package_count > 0:
        print('体检套餐已存在，跳过初始化')
        return
    
    packages = [
        {
            'name': '基础体检套餐A',
            'description': '适合健康人群的常规体检，包含基本检查项目，了解身体健康状况。',
            'price': 299.00,
            'original_price': 399.00,
            'category': '基础体检',
            'suitable_gender': 'all',
            'min_age': 18,
            'max_age': 60,
            'items': '''● 一般检查：身高、体重、血压、脉搏
● 内科：心肺听诊、腹部触诊
● 外科：皮肤、淋巴结、甲状腺
● 血常规：白细胞、红细胞、血小板等
● 尿常规：尿蛋白、尿糖、尿潜血等
● 肝功能：谷丙转氨酶、谷草转氨酶
● 肾功能：肌酐、尿素氮
● 血糖：空腹血糖
● 血脂：总胆固醇、甘油三酯
● 心电图
● 胸部X光''',
            'notes': '体检前一天晚上10点后禁食，检查当天需空腹。',
            'is_active': True
        },
        {
            'name': '入职体检套餐',
            'description': '专为入职体检设计，包含企事业单位要求的常规检查项目。',
            'price': 199.00,
            'original_price': None,
            'category': '入职体检',
            'suitable_gender': 'all',
            'min_age': 18,
            'max_age': 65,
            'items': '''● 一般检查：身高、体重、血压
● 内科：心肺听诊
● 外科：皮肤、脊柱四肢
● 血常规
● 尿常规
● 肝功能：谷丙转氨酶
● 胸部X光
● 心电图''',
            'notes': '入职体检专用，请携带身份证原件。',
            'is_active': True
        },
        {
            'name': '中年全面体检套餐',
            'description': '针对中年人群设计，包含心脑血管、肿瘤筛查等重点项目。',
            'price': 899.00,
            'original_price': 1299.00,
            'category': '中年体检',
            'suitable_gender': 'all',
            'min_age': 35,
            'max_age': 55,
            'items': '''● 一般检查：身高、体重、血压、脉搏
● 内科：心肺听诊、腹部触诊
● 外科：皮肤、淋巴结、甲状腺、前列腺(男)
● 眼科：视力、眼底
● 耳鼻喉科
● 血常规
● 尿常规
● 大便常规+潜血
● 肝功能全套
● 肾功能全套
● 血糖（空腹+餐后2小时）
● 血脂全套
● 肿瘤标志物：AFP、CEA、CA199
● 心电图
● 胸部CT
● 腹部彩超（肝、胆、胰、脾、肾）
● 甲状腺彩超
● 颈动脉彩超''',
            'notes': '中年人群建议每年体检一次，重点关注心脑血管和肿瘤筛查。',
            'is_active': True
        },
        {
            'name': '老年关爱体检套餐',
            'description': '专为老年人群设计，全面评估健康状况，重点筛查老年常见疾病。',
            'price': 1299.00,
            'original_price': 1699.00,
            'category': '老年体检',
            'suitable_gender': 'all',
            'min_age': 55,
            'max_age': 100,
            'items': '''● 一般检查：身高、体重、血压、脉搏
● 内科：心肺听诊、腹部触诊
● 外科
● 眼科：视力、眼压、眼底
● 耳鼻喉科
● 口腔科
● 血常规
● 尿常规
● 大便常规+潜血
● 肝功能全套
● 肾功能全套
● 血糖（空腹+糖化血红蛋白）
● 血脂全套
● 心肌酶谱
● 凝血功能
● 肿瘤标志物（AFP、CEA、CA199、PSA男/CA125女）
● 骨密度检测
● 心电图
● 胸部CT
● 腹部彩超
● 甲状腺彩超
● 颈动脉彩超
● 心脏彩超
● 经颅多普勒（TCD）''',
            'notes': '老年人体检建议有家属陪同，重点关注心脑血管和骨密度。',
            'is_active': True
        },
        {
            'name': '妇科专项体检套餐',
            'description': '专为女性设计，包含妇科检查、乳腺检查、HPV筛查等项目。',
            'price': 699.00,
            'original_price': 999.00,
            'category': '妇科体检',
            'suitable_gender': 'female',
            'min_age': 20,
            'max_age': 70,
            'items': '''● 一般检查
● 内科
● 外科
● 妇科检查：外阴、阴道、宫颈、子宫、附件
● 白带常规
● 宫颈TCT（液基细胞学检查）
● HPV检测（人乳头瘤病毒）
● 乳腺彩超
● 妇科彩超（子宫、附件）
● 血常规
● 尿常规
● 肝功能
● 肾功能
● 血糖
● 血脂
● 心电图
● 胸部X光''',
            'notes': '妇科检查请避开月经期，检查前24小时避免同房和阴道用药。',
            'is_active': True
        },
        {
            'name': '高端尊享体检套餐',
            'description': '高端全面体检，包含肿瘤精准筛查、心脑血管深度评估等。',
            'price': 2999.00,
            'original_price': 3999.00,
            'category': '高端体检',
            'suitable_gender': 'all',
            'min_age': 30,
            'max_age': 80,
            'items': '''● 一般检查+体成分分析
● 内科（含心电图）
● 外科
● 眼科（含眼压、眼底照相）
● 耳鼻喉科
● 口腔科
● 血常规五分类
● 尿常规
● 大便常规+潜血
● 肝功能全套
● 肾功能全套
● 血糖（空腹+糖化血红蛋白+胰岛素）
● 血脂全套
● 心肌酶谱
● 凝血功能
● 甲状腺功能
● 性激素六项
● 肿瘤标志物全套
● 胃功能三项
● 幽门螺杆菌（C14呼气试验）
● 胸部CT平扫+三维重建
● 头颅CT平扫
● 腹部CT平扫
● 甲状腺彩超
● 颈动脉彩超
● 心脏彩超
● 腹部彩超
● 前列腺彩超（男）/乳腺彩超（女）
● 经颅多普勒（TCD）
● 骨密度检测
● 肺功能检测
● 心电图
● 营养评估
● 健康咨询''',
            'notes': '高端体检套餐，包含深度影像检查和精准筛查项目。',
            'is_active': True
        }
    ]
    
    for pkg_data in packages:
        pkg = Package(**pkg_data)
        db.session.add(pkg)
    
    db.session.commit()
    print(f'创建了 {len(packages)} 个体检套餐')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print('数据库初始化完成')
        
        init_users()
        init_packages()
        
        print('=' * 50)
        print('初始化完成！')
        print('测试账户：')
        print('  管理员: admin / admin123')
        print('  护士:   nurse / nurse123')
        print('  医生:   doctor / doctor123')
        print('  患者:   patient / patient123')
        print('=' * 50)
