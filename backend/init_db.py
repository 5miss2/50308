from app import create_app, db
from app.models import User, Book, BookPrice

app = create_app()

with app.app_context():
    db.create_all()
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            phone='13800138000',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    staff = User.query.filter_by(username='staff').first()
    if not staff:
        staff = User(
            username='staff',
            email='staff@example.com',
            phone='13800138001',
            role='staff'
        )
        staff.set_password('staff123')
        db.session.add(staff)
    
    test_user = User.query.filter_by(username='test').first()
    if not test_user:
        test_user = User(
            username='test',
            email='test@example.com',
            phone='13800138002',
            role='user',
            points=1000
        )
        test_user.set_password('test123')
        db.session.add(test_user)
    
    sample_books = [
        {
            'isbn': '9787111213826',
            'title': 'Python核心编程',
            'author': 'Wesley J. Chun',
            'publisher': '机械工业出版社',
            'publish_date': '2008-05',
            'description': '本书是Python领域的经典著作，全面、深入地介绍了Python语言及其核心概念。',
            'category': '计算机',
            'original_price': 89.00,
            'estimated_price': 35.60,
            'final_price': 29.90
        },
        {
            'isbn': '9787302122609',
            'title': '数据结构',
            'author': '严蔚敏',
            'publisher': '清华大学出版社',
            'publish_date': '2007-03',
            'description': '本书详细介绍了各种常用数据结构及其基本操作，是计算机专业的经典教材。',
            'category': '计算机',
            'original_price': 35.00,
            'estimated_price': 14.00,
            'final_price': 12.00
        },
        {
            'isbn': '9787111178540',
            'title': '算法导论',
            'author': 'Thomas H. Cormen',
            'publisher': '机械工业出版社',
            'publish_date': '2006-09',
            'description': '本书全面覆盖了算法理论的方方面面，是算法领域的圣经级著作。',
            'category': '计算机',
            'original_price': 128.00,
            'estimated_price': 51.20,
            'final_price': 45.00
        },
        {
            'isbn': '9787020002207',
            'title': '红楼梦',
            'author': '曹雪芹',
            'publisher': '人民文学出版社',
            'publish_date': '1982-03',
            'description': '《红楼梦》是中国古典四大名著之首，是一部具有高度思想性和艺术性的伟大作品。',
            'category': '文学',
            'original_price': 59.80,
            'estimated_price': 23.90,
            'final_price': 19.90
        },
        {
            'isbn': '9787544238249',
            'title': '百年孤独',
            'author': '加西亚·马尔克斯',
            'publisher': '南海出版公司',
            'publish_date': '2011-06',
            'description': '《百年孤独》是魔幻现实主义文学的代表作，描写了布恩迪亚家族七代人的传奇故事。',
            'category': '文学',
            'original_price': 39.50,
            'estimated_price': 15.80,
            'final_price': 12.80
        },
        {
            'isbn': '9787508616348',
            'title': '经济学原理',
            'author': '曼昆',
            'publisher': '北京大学出版社',
            'publish_date': '2009-04',
            'description': '本书是世界上最流行的经济学教材，被誉为经济学的入门圣经。',
            'category': '经济',
            'original_price': 88.00,
            'estimated_price': 35.20,
            'final_price': 29.80
        }
    ]
    
    for book_data in sample_books:
        book = Book.query.filter_by(isbn=book_data['isbn']).first()
        if not book:
            book = Book(
                isbn=book_data['isbn'],
                title=book_data['title'],
                author=book_data['author'],
                publisher=book_data['publisher'],
                publish_date=book_data['publish_date'],
                description=book_data['description'],
                category=book_data['category'],
                status='available'
            )
            db.session.add(book)
            db.session.flush()
            
            book_price = BookPrice(
                book_id=book.id,
                original_price=book_data['original_price'],
                estimated_price=book_data['estimated_price'],
                final_price=book_data['final_price'],
                quality_condition='good'
            )
            db.session.add(book_price)
    
    db.session.commit()
    print('数据库初始化完成！')
    print('默认账号：')
    print('  管理员：admin / admin123')
    print('  工作人员：staff / staff123')
    print('  测试用户：test / test123')
