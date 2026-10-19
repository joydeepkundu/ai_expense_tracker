import base64
from io import BytesIO
from langchain.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from pydantic import BaseModel, Field

import os
from dotenv import load_dotenv

load_dotenv()
if "GEMINI_API_KEY" in os.environ and "GOOGLE_API_KEY" not in os.environ:
    os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

from typing import List

class ReceiptItem(BaseModel):
    item_name: str = Field(description="Name or description of the item")
    item_quantity: int = Field(description="Quantity of the item purchased")
    item_price: float = Field(description="Unit price of the item")
    total_item_price: float = Field(description="Total price calculated as quantity * price")

class ReceiptData(BaseModel):
    store_name: str = Field(description="Name of the store")
    store_location: str = Field(description="Full address of the store")
    store_phone: str = Field(description="Store phone number")
    purchase_date: str = Field(description="Date of the purchase. Format: YYYY-MM-DD")
    purchase_time: str = Field(description="Time of the purchase")
    payment_method: str = Field(description="Method of payment (e.g., Visa, Cash)")
    total_amount: float = Field(description="Final total amount paid")
    amount_due: float = Field(description="Amount due, usually 0.00 after payment")
    tax_amount: float = Field(description="Total tax amount included in the purchase")
    currency: str = Field(description="Currency of the amounts (e.g., USD, EUR, INR)")
    category: str = Field(description="Category of the item (e.g., Grocery, Electronics, Medicine etc.)")
    items: List[ReceiptItem] = Field(description="List of items purchased")

llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')
# llm = llm.bind_tools([web_search])

agent = create_agent(
    model= llm,
    # tools=[web_search],
    system_prompt="You are a helpful assistant that can answer questions and perform tasks based on user input.",
    # checkpointer=InMemorySaver()
    response_format=ReceiptData
)

def extract_receipt_data(encode_image):
    print("Encoded image received for processing.")
    
    image_message = HumanMessage(
        content=[
            {"type": "text", "text": "Extract the information from this image like store, location, items purchased, date and time" },
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{encode_image}"} 
            }
        ]
    )

    multimodal_response = agent.invoke({
        'messages' : [image_message]
    })
    
    return multimodal_response