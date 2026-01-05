import requests
import json
import time
import os

# Configuration
ACCOUNT_ID = ""
SITE_ID = ""
API_KEY = os.getenv("API_KEY")

# Currency rate multiplier
PRICE_MULTIPLIER = 0.511292

# API endpoints
BASE_URL = "https://www.wixapis.com"
PRODUCTS_URL = f"{BASE_URL}/stores/v1/products/query"
UPDATE_URL = f"{BASE_URL}/stores/v1/products"

# Headers for authentication
headers = {
    "Authorization": API_KEY,
    "wix-site-id": SITE_ID,
    "wix-account-id": ACCOUNT_ID,
    "Content-Type": "application/json"
}


payload = {
        "query": {
            "paging": {
                "limit": 1
            }
        }
    }

payload_variants = {
        "query": {
            "paging": {
                "limit": 50
            }
        }
    }
response = requests.post(PRODUCTS_URL, headers=headers, json=payload)

if response.status_code != 200:
    print(f"Error fetching products: {response.status_code}")
    print(response.text)
    exit

data = response.json()
product_num = data["totalResults"]
i = 1
with open("log.txt", "a") as f:
    while i < product_num:
        payload = {
            "query": {
                "paging": {
                    "limit": 1,
                    "offset": i
                }
            }
        }
        response = requests.post(PRODUCTS_URL, headers=headers, json=payload)

        if response.status_code != 200:
            print(f"Error fetching products: {response.status_code}")
            print(response.text)
            f.write(f"num: {i}\n")

        data = response.json()
        product_id = data["products"][0]["id"]
        price = data["products"][0]["price"]["price"]
        currency = data["products"][0]["price"]["currency"]

        product_name = data["products"][0]["name"]

        if isinstance(price, int | float):
            new_price = round(price * PRICE_MULTIPLIER, 2)
        else:
            new_price = price

        url = f"{UPDATE_URL}/{product_id}"

        payload = {
            "product": {
                "priceData": {
                    "price": new_price
                },
                "convertedPriceData": {
                    "price": new_price
                }
            }
        }

        response = requests.patch(url, headers=headers, json=payload)
        if response.status_code == 200:
            print(f"[{i+1}/{product_num}] Updated product {product_name} ID {product_id} price from {price} to {new_price}")
        else:
            print(f"[{i+1}/{product_num}] Failed to update product {product_name} ID {product_id}. Status code: {response.status_code}")
            print(response.text)
            f.write(f"product_id: {product_id}\n")

        print("Updating variants")
        variants_url = f"{UPDATE_URL}/{product_id}/variants/query"
        response = requests.post(variants_url, headers=headers, json=payload_variants)
        if response.status_code == 200:

            data_variants = response.json()
            variant_url = f"{UPDATE_URL}/{product_id}/variants"
            k=0
            while k < len(data_variants["variants"]):
                variant_id = data_variants["variants"][k]["id"]
                variant_price = data_variants["variants"][k]["variant"]["priceData"]["price"]
                if isinstance(variant_price, int | float):
                    new_variant_price = round(variant_price * PRICE_MULTIPLIER, 2)
                else:
                    new_variant_price = variant_price

                variant_payload = {
                    "variants":
                        [
                            {
                                "variantIds": [ variant_id ],
                                "price": new_variant_price
                            }
                        ]

                    }
                response = requests.patch(variant_url, headers=headers, json=variant_payload)
                if response.status_code == 200:
                    print(f"    Updated")
                else:
                    print(f"    Failed to update ")
                    f.write(f"variant_id: {variant_id}\n")
                print(response.text)
                time.sleep(1)
                k += 1

        else:
            print(f"Error fetching VARIANTS: {response.status_code}")
            print(response.text)
        time.sleep(1)
        i += 1
f.close()
