from urllib import response

import streamlit as st
from PIL import Image
import base64
from io import BytesIO
import pandas as pd
from matplotlib import pyplot as plt
# from langchain.messages import HumanMessage
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.agents import create_agent
# from pydantic import BaseModel, Field

# from dotenv import load_dotenv

from process_invoice import extract_receipt_data
from db import get_all_receipts_as_df
from db import save_receipt_to_db
from db import get_all_items_as_df
from db import bulk_insert_receipts_basic

# load_dotenv()

# Encode an image as base64
# def encode_image(image_path):
#     with open(image_path, "rb") as image_file:
#         return base64.b64encode(image_file.read()).decode('utf-8')

def encode_image(image):
    buffered = BytesIO()
    image.save(buffered, format=image.format)
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# from typing import List

# class ReceiptItem(BaseModel):
#     item_name: str = Field(description="Name or description of the item")
#     item_quantity: int = Field(description="Quantity of the item purchased")
#     item_price: float = Field(description="Unit price of the item")
#     total_item_price: float = Field(description="Total price calculated as quantity * price")

# class ReceiptData(BaseModel):
#     store_name: str = Field(description="Name of the store")
#     store_location: str = Field(description="Full address of the store")
#     store_phone: str = Field(description="Store phone number")
#     purchase_date: str = Field(description="Date of the purchase")
#     purchase_time: str = Field(description="Time of the purchase")
#     payment_method: str = Field(description="Method of payment (e.g., Visa, Cash)")
#     total_amount: float = Field(description="Final total amount paid")
#     amount_due: float = Field(description="Amount due, usually 0.00 after payment")
#     tax_amount: float = Field(description="Total tax amount included in the purchase")
#     items: List[ReceiptItem] = Field(description="List of items purchased")
    
# llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')
# # llm = llm.bind_tools([web_search])

# agent = create_agent(
#     model= llm,
#     # tools=[web_search],
#     system_prompt="You are a helpful assistant that can answer questions and perform tasks based on user input.",
#     # checkpointer=InMemorySaver()
#     response_format=ReceiptData
# )

import streamlit as st
from PIL import Image

st.title("📊 Expense Tracker")
st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")

st.write("Welcome to the Expense Tracker! Upload your receipts to extract and manage your expenses efficiently. You can also view your expense data and insights in the 'View Expense Data' tab.")

upload_tab, upload_csv_tab, view_tab = st.tabs(["Upload Receipt", "Bulk Upload as CSV", "View Expense Data"])

with upload_tab:
    uploaded_file = st.file_uploader("Choose an image file", 
                                    type=["png", "jpg", "jpeg", "webp"])

    if uploaded_file is not None:
        # Read and display the image
        image = Image.open(uploaded_file)
        
        # Show image details
        st.write(f"Filename: {uploaded_file.name}")
        st.write(f"Format: {image.format}")
        st.write(f"Size: {image.size}")

        # Resize image
        resized_image = image.resize((300, 450))
        
        # Display resized image
        st.image(resized_image, caption="🧾 Uploaded Invoice / Receipt")

        # st.code(f"Base64: {encode_image(image)}")
        with st.spinner("Processing the image with the model..."):
            # image_message = HumanMessage(
            #     content=[
            #         {"type": "text", "text": "Extract the information from this image like store, location, items purchased, date and time" },
            #         {
            #             "type": "image_url",
            #             "image_url": {"url": f"data:image/jpeg;base64,{encode_image(image)}"} 
            #         }
            #     ]
            # )

            # multimodal_response = agent.invoke({
            #     'messages' : [image_message]
            # })
            # # st.write(multimodal_response['messages'][-1].content)
            
            # # st.write(multimodal_response['structured_response'])
            
            multimodal_response = extract_receipt_data(encode_image(image))
            
            if multimodal_response['structured_response']:
                invoice_data = multimodal_response['structured_response']    
                st.write("### Extracted Receipt Data")
                st.write(f"**Store Name:** {invoice_data.store_name}")
                st.write(f"**Store Location:** {invoice_data.store_location}")
                st.write(f"**Store Phone:** {invoice_data.store_phone}")
                st.write(f"**Purchase Date:** {invoice_data.purchase_date}")
                st.write(f"**Purchase Time:** {invoice_data.purchase_time}")
                st.write(f"**Payment Method:** {invoice_data.payment_method}")
                st.write(f"**Total Amount:** {invoice_data.total_amount}")
                st.write(f"**Amount Due:** {invoice_data.amount_due}")
                st.write(f"**Tax Amount:** {invoice_data.tax_amount}")
                st.write(f"**Currency:** {invoice_data.currency}")
                st.write(f"**Category:** {invoice_data.category}")
                
                st.write("#### Items Purchased:")
                st.table([{
                    "Item Name": item.item_name,
                    "Quantity": item.item_quantity,
                    "Unit Price": item.item_price,
                    "Total Item Price": item.total_item_price
                } for item in invoice_data.items])
            #     for item in invoice_data.items:
            #         st.write(f"- **{item.item_name}**: Quantity {item.item_quantity}, Unit Price ${item.item_price}, Total ${item.total_item_price}")
            else:
                st.write("No structured response received from the agent.")

            st.write("### Save Extracted Data to Database")
            if st.button("Save to Database"):
                if multimodal_response['structured_response']:
                    invoice_data = multimodal_response['structured_response']
                    save_receipt_to_db(invoice_data)
                    st.success("Receipt data saved to database successfully!")
                else:
                    st.error("No structured data available to save.")     
with upload_csv_tab:
    st.info("Bulk upload functionality is coming soon! In the meantime, you can upload individual receipts using the 'Upload Receipt' tab.")
    uploaded_file_csv = st.file_uploader("Choose an CSV file", 
                                    type=["csv"])
    
    if uploaded_file_csv is not None:
        uploaded_data = pd.read_csv(uploaded_file_csv)
        st.write("### Uploaded CSV Data")
        st.dataframe(uploaded_data)
        
        if st.button("Save CSV Data to Database"):
            uploaded_data_list = uploaded_data.to_dict(orient='records')
            bulk_insert_receipts_basic(uploaded_data_list)
            st.success("Bulk receipt data saved to database successfully!")
        
    
with view_tab:
    st.info("Note: The above data is based on the receipts you have uploaded and saved to the database.")
    if st.button("Load or Refresh Data"):
        # st.write("### All Expenses in Database")
        receipts_df = get_all_receipts_as_df()
        items_df = get_all_items_as_df()
        if not receipts_df.empty:
            
            dashboard_tab, data_tab = st.tabs(["Dashboard", "Raw Data"])
            
            with dashboard_tab:
                total_spent = receipts_df['total_amount'].sum()            
                total_due = receipts_df['amount_due'].sum()
                most_spent_category = receipts_df.groupby('category')['total_amount'].sum().idxmax()
                most_visited_stores = receipts_df['store_name'].value_counts().head(5)
                most_used_payment_methods = receipts_df['payment_method'].value_counts().head(5)
                most_spent_categories = receipts_df.groupby('category')['total_amount'].sum().sort_values(ascending=False).head(5)
                
                st.subheader("Summary of Expense Data")
        
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(label="Total Amount Spent", value=f"₹{total_spent:,.2f}")
                    st.write("#### Most Visited Stores")
                    st.bar_chart(most_visited_stores)
                
                with col2:
                    st.metric(label="Total Amount Due", value=f"₹{total_due:,.2f}")
                    st.write("#### Most Used Payment Methods")
                    st.bar_chart(most_used_payment_methods)
                    
                with col3:
                    st.metric(label="Most Spent On", value=most_spent_category)
                    st.write("#### Most Spent Categories")
                    st.bar_chart(most_spent_categories)

                receipts_df['purchase_date'] = pd.to_datetime(receipts_df['purchase_date'])

                # Resample by month and sum total_amount
                monthly_data = receipts_df.set_index('purchase_date').resample('ME')['total_amount'].sum()
                # print(monthly_data)
                st.write("#### Monthly Spending Trend")
                st.line_chart(monthly_data, color='violet')
            
            with data_tab:
                st.dataframe(receipts_df)     
        else:
            st.write("No expense data found in the database.")