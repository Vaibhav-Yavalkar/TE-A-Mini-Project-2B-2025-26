import requests

def test_recommendations(gender=None, articleType=None):
    url = "http://localhost:5000/recommendations"
    params = {}
    if gender: params['gender'] = gender
    if articleType: params['articleType'] = articleType
    
    try:
        response = requests.get(url, params=params)
        print(f"URL: {response.url}")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Full Data Keys: {list(data.keys())}")
        if data.get('success'):
            products = data.get('products', [])
            print(f"Found {len(products)} products")
            if products:
                print(f"Sample product: {products[0].get('productDisplayName', 'N/A')}")
        else:
            print(f"API Error: {data.get('error')}")
    except Exception as e:
        print(f"Exception: {e}")


if __name__ == "__main__":
    print("Testing Men's Jeans:")
    test_recommendations(gender="Men", articleType="Jeans")
    
    print("\nTesting Men's Tshirts:")
    test_recommendations(gender="Men", articleType="Tshirts")
