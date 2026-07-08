# How To Use Notion API with Python to Automate Notetaking?

# Imports
import requests,json
from datetime import datetime

# Custom Markdown Parser




# Get Notion KEY + Database ID
NOTION_KEY = "ntn_tA695857433ahZDKbn5TmpTtFBCQbUqsi6seNAj13R48yu"
DB_ID          = "39302979f1198081a570f87419460069"

# Define Content for Notion Page
page_name = 'Test Page 01'
today = datetime.now().isoformat()      # Notion needs ISO format
content   = """# Heading 1


## Heading 2
Here is regular paragraph.


### Heading 3
We can even use **bold**. *italic*, or ***bold italic*** text.
"""

# Define Content Blocks for The Page
children_blocks =  [
    # ── Heading 1 ───────────────────────────────────────────────
    {
        "object": "block",
        "type": "heading_1",
        "heading_1": {
            "rich_text": [
                {
                    "type": "text",
                    "text": {
                        "content": "Heading 1"
                    }
                }
            ]
        }
    },

    # ── Paragraph ───────────────────────────────────────────────
    {
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [
                {
                    "type": "text",
                    "text": {
                        "content": "Here is a regular paragraph."
                    }
                }
            ]
        }
    },

    # ── Heading 2 ───────────────────────────────────────────────
    {
        "object": "block",
        "type": "heading_2",
        "heading_2": {
            "rich_text": [
                {
                    "type": "text",
                    "text": {
                        "content": "Heading 2"
                    }
                }
            ]
        }
    },

    # ── Paragraph with bold / italic / bold-italic ───────────────────────────────
    {
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [
                # Plain text
                {
                    "type": "text",
                    "text": {
                        "content": "We can even use "
                    }
                },

                # **bold**
                {
                    "type": "text",
                    "text": {
                        "content": "bold"
                    },
                    "annotations": {
                        "bold": True
                    }
                },

                {
                    "type": "text",
                    "text": {
                        "content": ", "
                    }
                },

                # *italic*
                {
                    "type": "text",
                    "text": {
                        "content": "italic"
                    },
                    "annotations": {
                        "italic": True
                    }
                },

                {
                    "type": "text",
                    "text": {
                        "content": ", or "
                    }
                },

                # ***bold italic***
                {
                    "type": "text",
                    "text": {
                        "content": "bold italic"
                    },
                    "annotations": {
                        "bold": True,
                        "italic": True
                    }
                },

                {
                    "type": "text",
                    "text": {
                        "content": " text."
                    }
                }
            ]
        }
    }
]












# Setup Header for Notion API Request
headers = {
    'Authorization' : 'Bearer ' + NOTION_KEY,
    'Content-Type' : 'application/json',
    'Notion-Version' : '2022-06-28'     # Use Latest Version

}


# Setup Data for Notion API Request
data = {
    "parent": {"database_id" : DB_ID},
    "children": children_blocks,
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




