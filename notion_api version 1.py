# How To Use Notion API with Python to Automate Notetaking?

# Imports
import requests,json
from datetime import datetime

# Get Notion KEY + Database ID
NOTION_KEY = "ntn_tA695857433ahZDKbn5TmpTtFBCQbUqsi6seNAj13R48yu"
DB_ID          = "39302979f1198081a570f87419460069"

# Define COntent for Notion Page
page_name = 'Test Page 01'
today = datetime.now().isoformat()      # Notion needs ISO format
content   = """# Heading 1


## Heading 2
Here is regular paragraph.


### Heading 3
We can even use **bold**. *italic*, or ***bold italic*** text.
"""

# Setup Header for Notion API Request
headers = {
    'Authorization' : 'Bearer ' + NOTION_KEY,
    'Content-Type' : 'application/json',
    'Notion-Version' : '2022-06-28'     # Use Latest Version

}


# Setup Data for Notion API Request
data = {
    "parent": {"database_id" : DB_ID},
    "children": [],
    "properties": {
        "Name": {
            "title": [
                {"text": {"content": page_name}}
            ]
        },

        "Date": {
            "date": {
                "start": today
            }
        }




    },

}

# Send post request ---> means to write somethig to the server
response = requests.post(
    "https://api.notion.com/v1/pages",
    headers = headers,
    data = json.dumps(data)
)


# Verify Status---> gets the status of the response
if response.status_code == 200:

    print("Page created successfully!")
    print("Page ID:", response.json()["id"])

else:

    print("Failed to create page!")
    print(response.status_code, response.text)

