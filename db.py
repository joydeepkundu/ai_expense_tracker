from sqlalchemy import Date, create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker 
import pandas as pd

Base = declarative_base()

class ReceiptDB(Base):
    __tablename__ = 'receipts'
    id = Column(Integer, primary_key=True)
    store_name = Column(String)
    store_location = Column(String)
    store_phone = Column(String)
    purchase_date = Column(String)
    purchase_time = Column(String)
    payment_method = Column(String)
    total_amount = Column(Float)
    amount_due = Column(Float)
    tax_amount = Column(Float)
    currency = Column(String)
    category = Column(String) 
    # Relationship to items
    items = relationship("ItemDB", back_populates="receipt")

class ItemDB(Base):
    __tablename__ = 'items'
    id = Column(Integer, primary_key=True)
    receipt_id = Column(Integer, ForeignKey('receipts.id'))
    item_name = Column(String)
    item_quantity = Column(Integer)
    item_price = Column(Float)
    total_item_price = Column(Float)
    receipt = relationship("ReceiptDB", back_populates="items")

# Setup the engine
engine = create_engine('sqlite:///receipts.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def save_receipt_to_db(receipt_data):
    print("Saving receipt data to database...")
    
    session = Session()
    
    # Create the main receipt record
    new_receipt = ReceiptDB(
        store_name=receipt_data.store_name,
        store_location=receipt_data.store_location,
        store_phone=receipt_data.store_phone,
        purchase_date=receipt_data.purchase_date,
        purchase_time=receipt_data.purchase_time,
        payment_method=receipt_data.payment_method,
        total_amount=receipt_data.total_amount,
        amount_due=receipt_data.amount_due,
        tax_amount=receipt_data.tax_amount,
        category=receipt_data.category,
        currency=receipt_data.currency
    )
    
    # Add associated items
    for item in receipt_data.items:
        new_item = ItemDB(
            item_name=item.item_name,
            item_quantity=item.item_quantity,
            item_price=item.item_price,
            total_item_price=item.total_item_price
        )
        new_receipt.items.append(new_item)
    
    session.add(new_receipt)
    session.commit()
    session.close()
    
def bulk_insert_receipts_basic(receipt_data_list):
    # print(receipt_data_list)
    print("Performing bulk insert of receipt data to database...", end=" ")
    session = Session()
    
    # Create a list of your DB objects
    db_objects = [
        ReceiptDB(
            store_name=row['store_name'],
            store_location=row['store_address'],
            store_phone=row['store_phone'],
            purchase_date=row['purchase_date'],
            purchase_time=row['purchase_time'],
            payment_method=row['payment_method'],
            total_amount=row['total_amount'],
            amount_due=row.get('amount_due', 0.0),  # Default to 0.0 if not provided
            tax_amount=row.get('tax_amount', 0.0),  # Default to 0.0 if not provided
            currency=row.get('currency', 'INR'),  # Default to 'INR' if not provided
            category=row.get('category', 'General'),
            items=[]
        ) 
        for row in receipt_data_list
    ]
    
    # Add them all at once
    session.add_all(db_objects)
    session.commit() # One single disk write!
    session.close()
    print(".. Done!")
    
def object_as_dict(obj):
    return {k: v for k, v in vars(obj).items() if not k.startswith('_')}

def get_all_receipts_as_df():
    session = Session()
    # Fetch all records
    data = session.query(ReceiptDB).all()
    data = [object_as_dict(r) for r in data] 
    session.close()
    return pd.DataFrame(data)

# def get_all_items_as_df():
#     session = Session()
#     # Fetch all records
#     data = session.query(ItemDB).all()

#     data = [object_as_dict(r) for r in data] 
       
#     # # Convert list of objects to a list of dictionaries
#     # data = pd.DataFrame([vars(r) for r in data])
    
#     session.close()
#     return pd.DataFrame(data)
