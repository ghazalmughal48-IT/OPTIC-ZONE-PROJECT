import os
from datetime import datetime, timezone
from pymongo import MongoClient, ASCENDING, DESCENDING

URI=os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME=os.getenv("MONGO_DB_NAME", "opticzone_db")
client=MongoClient(URI)
db=client[DB_NAME]

products=[
{'product_id': 101, 'name': 'Classic Black Frame', 'category': 'glasses', 'price': 2500, 'image': '/files/White Bg/1.jpg', 'overlay': '/files/overlays/1.png', 'stock': 20},
{'product_id': 102, 'name': 'Black Wooden Style', 'category': 'glasses', 'price': 3200, 'image': '/files/White Bg/2.jpg', 'overlay': '/files/overlays/2.png', 'stock': 20},
{'product_id': 103, 'name': 'Round Platinium Frame', 'category': 'glasses', 'price': 4000, 'image': '/files/White Bg/3.jpg', 'overlay': '/files/overlays/3.png', 'stock': 20},
{'product_id': 104, 'name': 'Aura Farm Glasses', 'category': 'glasses', 'price': 2800, 'image': '/files/White Bg/4.jpg', 'overlay': '/files/overlays/4.png', 'stock': 20},
{'product_id': 105, 'name': 'Aviator Black', 'category': 'glasses', 'price': 3500, 'image': '/files/White Bg/5.jpg', 'overlay': '/files/overlays/5.png', 'stock': 20},
{'product_id': 106, 'name': 'Tortoise Shell', 'category': 'glasses', 'price': 3800, 'image': '/files/White Bg/6.jpg', 'overlay': '/files/overlays/6.png', 'stock': 20},
{'product_id': 107, 'name': 'Black Cat Eye', 'category': 'glasses', 'price': 2200, 'image': '/files/White Bg/7.jpg', 'overlay': '/files/overlays/7.png', 'stock': 20},
{'product_id': 108, 'name': 'Full Rim Black', 'category': 'glasses', 'price': 1800, 'image': '/files/White Bg/8.jpg', 'overlay': '/files/overlays/8.png', 'stock': 20},
{'product_id': 109, 'name': 'Half Rim Brown', 'category': 'glasses', 'price': 2100, 'image': '/files/White Bg/9.jpg', 'overlay': '/files/overlays/9.png', 'stock': 20},
{'product_id': 110, 'name': 'Slim Metal Frame', 'category': 'glasses', 'price': 4500, 'image': '/files/White Bg/10.jpg', 'overlay': '/files/overlays/10.png', 'stock': 20},
{'product_id': 111, 'name': 'Square Black Frame', 'category': 'glasses', 'price': 2700, 'image': '/files/White Bg/11.jpg', 'overlay': '/files/overlays/11.png', 'stock': 20},
{'product_id': 112, 'name': 'Oval Rose Gold', 'category': 'glasses', 'price': 3900, 'image': '/files/White Bg/12.jpg', 'overlay': '/files/overlays/12.png', 'stock': 20},
{'product_id': 113, 'name': 'Rectangular Transparent', 'category': 'glasses', 'price': 2300, 'image': '/files/White Bg/13.jpg', 'overlay': '/files/overlays/13.png', 'stock': 20},
{'product_id': 114, 'name': 'Brown Edge Frame', 'category': 'glasses', 'price': 1500, 'image': '/files/White Bg/14.jpg', 'overlay': '/files/overlays/14.png', 'stock': 20},
{'product_id': 115, 'name': 'Titanium Lightweight', 'category': 'glasses', 'price': 6000, 'image': '/files/White Bg/15.jpg', 'overlay': '/files/overlays/15.png', 'stock': 20},
{'product_id': 201, 'name': 'Daily Clear Lens', 'category': 'lenses', 'price': 1200, 'image': '/files/lenses/1.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 202, 'name': 'Monthly Green Lens', 'category': 'lenses', 'price': 1500, 'image': '/files/lenses/2.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Green'},
{'product_id': 203, 'name': 'Blue Color Lens', 'category': 'lenses', 'price': 1800, 'image': '/files/lenses/3.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Blue'},
{'product_id': 204, 'name': 'Green Hazel Lens', 'category': 'lenses', 'price': 1600, 'image': '/files/lenses/4.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Hazel Green'},
{'product_id': 205, 'name': 'Grey Toric Lens', 'category': 'lenses', 'price': 2000, 'image': '/files/lenses/5.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Grey'},
{'product_id': 206, 'name': 'Golden Cosmetic Lens', 'category': 'lenses', 'price': 1400, 'image': '/files/lenses/6.jpg', 'stock': 50, 'type': 'daily', 'color': 'Golden'},
{'product_id': 207, 'name': 'Honey Color Lens', 'category': 'lenses', 'price': 1700, 'image': '/files/lenses/7.jpg', 'stock': 50, 'type': 'daily', 'color': 'Honey'},
{'product_id': 208, 'name': 'Red Fantasy Lens', 'category': 'lenses', 'price': 1900, 'image': '/files/lenses/8.jpg', 'stock': 50, 'type': 'daily', 'color': 'Red'},
{'product_id': 209, 'name': 'Extended Wear Lens', 'category': 'lenses', 'price': 2200, 'image': '/files/lenses/9.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 210, 'name': 'Astigmatism Lens', 'category': 'lenses', 'price': 2400, 'image': '/files/lenses/10.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 211, 'name': 'Multifocal Lens', 'category': 'lenses', 'price': 2800, 'image': '/files/lenses/11.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 212, 'name': 'UV Protection Lens', 'category': 'lenses', 'price': 1600, 'image': '/files/lenses/12.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 213, 'name': 'Silicon Hydrogel', 'category': 'lenses', 'price': 2100, 'image': '/files/lenses/13.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
{'product_id': 214, 'name': 'Weekly Disposable', 'category': 'lenses', 'price': 1300, 'image': '/files/lenses/14.jpg', 'stock': 50, 'type': 'weekly', 'color': 'Clear'},
{'product_id': 215, 'name': 'Ocean Green Lens', 'category': 'lenses', 'price': 1850, 'image': '/files/lenses/15.jpg', 'stock': 50, 'type': 'daily', 'color': 'Green'}
]

for p in products:
    p=dict(p)
    p.setdefault('created_at', datetime.now(timezone.utc))
    category=p['category']
    db.products.update_one({'product_id':p['product_id']},{'$set':{k:v for k,v in p.items() if k not in {'stock','created_at'}},'$setOnInsert':{'stock':p['stock'],'created_at':p['created_at']}},upsert=True)

# Useful indexes for live operations.
db.users.create_index([('django_user_id',ASCENDING)],unique=True,sparse=True)
db.users.create_index([('email',ASCENDING)],unique=True)
db.products.create_index([('product_id',ASCENDING)],unique=True)
db.products.create_index([('category',ASCENDING)])
db.products.create_index([('stock',ASCENDING)])
db.orders.create_index([('order_id',ASCENDING)],unique=True)
db.orders.create_index([('django_user_id',ASCENDING),('created_at',DESCENDING)])
db.orders.create_index([('manual_checkout_id',ASCENDING)],unique=True,sparse=True)
db.cart.create_index([('django_user_id',ASCENDING)],unique=True)
db.contacts.create_index([('created_at',DESCENDING)])
db.checkout_sessions.create_index([('manual_checkout_id',ASCENDING)],unique=True)
db.payments.create_index([('manual_checkout_id',ASCENDING)],unique=True)

print('OpticZone MongoDB ready:',DB_NAME)
print('Products:',db.products.count_documents({}))
print('Users:',db.users.count_documents({}))
print('Orders:',db.orders.count_documents({}))
print('Cart documents:',db.cart.count_documents({}))
print('Contacts:',db.contacts.count_documents({}))
client.close()