from app import create_app, db
from app.models import User, Book, Order, OrderItem, PointsHistory, QualityCheck, BookPrice

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Book': Book, 'Order': Order, 
            'OrderItem': OrderItem, 'PointsHistory': PointsHistory,
            'QualityCheck': QualityCheck, 'BookPrice': BookPrice}

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
