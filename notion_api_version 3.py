# How To Use Notion API with Python to Automate Notetaking?

# Imports
import requests,json, re
from datetime import datetime

# Custom Markdown Parser
# Custom Markdown Parser Class

# 📦 Markdown to Notion Parser
class MarkdownToNotionParser:
    def __init__(self, markdown_text):
        self.markdown = markdown_text.strip()
        self.blocks = []

    def parse(self):
        lines = self.markdown.split('\n')
        buffer = []

        in_code_block = False
        code_language = "plain text"
        code_lines = []

        for line in lines:
            stripped_line = line.strip()

            if stripped_line.startswith("```"):
                if not in_code_block:
                    self._flush_buffer(buffer)
                    in_code_block = True
                    code_language = stripped_line[3:].strip() or "plain text"
                    code_lines = []
                else:
                    self.blocks.append(self._make_code_block("\n".join(code_lines), code_language))
                    in_code_block = False
                    code_language = "plain text"
                    code_lines = []
                continue

            if in_code_block:
                code_lines.append(line)
                continue

            if stripped_line == "":
                self._flush_buffer(buffer)
                continue

            buffer.append(line)

        if in_code_block:
            self.blocks.append(self._make_code_block("\n".join(code_lines), code_language))

        self._flush_buffer(buffer)
        return self.blocks

    def _flush_buffer(self, buffer):
        if not buffer:
            return

        for line in buffer:
            self.blocks.extend(self._parse_line(line))

        buffer.clear()

    def _parse_line(self, line):
        line = line.rstrip()

        # Headings
        if line.startswith('### '):
            return [self._make_heading(line[4:], level=3)]
        elif line.startswith('## '):
            return [self._make_heading(line[3:], level=2)]
        elif line.startswith('# '):
            return [self._make_heading(line[2:], level=1)]

        # Quote
        elif line.startswith('> '):
            return [self._make_quote(line[2:])]

        # Numbered List
        elif re.match(r'\d+\.\s+', line):
            return [self._make_list_item(line, numbered=True)]

        # Bullet List
        elif line.startswith('- ') or line.startswith('* '):
            return [self._make_list_item(line, numbered=False)]

        # Paragraph
        else:
            return [self._make_paragraph(line)]

    def _make_heading(self, text, level):
        return {
            "object": "block",
            "type": f"heading_{level}",
            f"heading_{level}": {
                "rich_text": self._parse_rich_text(text)
            }
        }

    def _make_paragraph(self, text):
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": self._parse_rich_text(text)
            }
        }

    def _make_quote(self, text):
        return {
            "object": "block",
            "type": "quote",
            "quote": {
                "rich_text": self._parse_rich_text(text)
            }
        }

    def _make_list_item(self, text, numbered=False):
        match = re.match(r'(\d+\.\s+|-\s+|\*\s+)(.*)', text)

        if not match:
            return self._make_paragraph(text)

        content = match.group(2)
        block_type = 'numbered_list_item' if numbered else 'bulleted_list_item'

        return {
            "object": "block",
            "type": block_type,
            block_type: {
                "rich_text": self._parse_rich_text(content)
            }
        }

    def _make_code_block(self, code, language="plain text"):
        language = self._clean_code_language(language)

        return {
            "object": "block",
            "type": "code",
            "code": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": code
                        }
                    }
                ],
                "language": language
            }
        }

    def _clean_code_language(self, language):
        language = language.lower().strip()

        language_map = {
            "py": "python",
            "python": "python",
            "js": "javascript",
            "javascript": "javascript",
            "html": "html",
            "css": "css",
            "json": "json",
            "java": "java",
            "c": "c",
            "cpp": "c++",
            "c++": "c++",
            "sql": "sql",
            "txt": "plain text",
            "text": "plain text",
            "plain text": "plain text"
        }

        return language_map.get(language, "plain text")

    def _parse_rich_text(self, text):
        pattern = re.compile(
            r'(`.*?`|\[.*?\]\(.*?\)|\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*)'
        )

        fragments = []
        last_index = 0

        for match in pattern.finditer(text):
            if match.start() > last_index:
                fragments.append(
                    self._make_rich_text_object(text[last_index:match.start()])
                )

            fragment = match.group(0)
            annotations = {
                "bold": False,
                "italic": False,
                "strikethrough": False,
                "underline": False,
                "code": False,
                "color": "default"
            }

            link = None

            if fragment.startswith('`') and fragment.endswith('`'):
                fragment = fragment[1:-1]
                annotations["code"] = True

            elif re.match(r'\[.*?\]\(.*?\)', fragment):
                link_match = re.match(r'\[(.*?)\]\((.*?)\)', fragment)
                fragment = link_match.group(1)
                link = link_match.group(2)

            elif fragment.startswith('***') and fragment.endswith('***'):
                fragment = fragment[3:-3]
                annotations["bold"] = True
                annotations["italic"] = True

            elif fragment.startswith('**') and fragment.endswith('**'):
                fragment = fragment[2:-2]
                annotations["bold"] = True

            elif fragment.startswith('*') and fragment.endswith('*'):
                fragment = fragment[1:-1]
                annotations["italic"] = True

            fragments.append(
                self._make_rich_text_object(fragment, annotations, link)
            )

            last_index = match.end()

        if last_index < len(text):
            fragments.append(
                self._make_rich_text_object(text[last_index:])
            )

        return fragments

    def _make_rich_text_object(self, content, annotations=None, link=None):
        if annotations is None:
            annotations = {
                "bold": False,
                "italic": False,
                "strikethrough": False,
                "underline": False,
                "code": False,
                "color": "default"
            }

        text_object = {
            "content": content
        }

        if link:
            text_object["link"] = {
                "url": link
            }

        return {
            "type": "text",
            "text": text_object,
            "annotations": annotations
        }



# Get Notion KEY + Database ID
NOTION_KEY = "ntn_tA695857433ahZDKbn5TmpTtFBCQbUqsi6seNAj13R48yu"
DB_ID          = "39302979f1198081a570f87419460069"

# Define Content for Notion Page
page_name = 'Finally, The Proper Notion Summary Page Is Here!'
today = datetime.now().isoformat()      # Notion needs ISO format
content = """# Heading 1

## Heading 2

Here is a regular paragraph.

### Heading 3

We can even use **bold**, *italic*, or ***bold italic*** text.

> This is a quote.

- Bullet item 1
* Bullet item 2

1. Numbered item 1
2. Numbered item 2

Inline code is: `print('Hello World')`

BlockCode:

💡python
def foo():
    print('Hello')
...



"""





# Define Content Blocks for The Page
# Parse Markdown + Notion Blocks
parser = MarkdownToNotionParser(content)
children_blocks = parser.parse()




# children_blocks = [
#     # ── Heading 1 ───────────────────────────────────────────────
#     {
#         "object": "block",
#         "type": "heading_1",
#         "heading_1": {
#             "rich_text": [
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "Heading 1"
#                     }
#                 }
#             ]
#         }
#     },
#
#     # ── Paragraph ───────────────────────────────────────────────
#     {
#         "object": "block",
#         "type": "paragraph",
#         "paragraph": {
#             "rich_text": [
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "Here is a regular paragraph."
#                     }
#                 }
#             ]
#         }
#     },
#
#     # ── Heading 2 ───────────────────────────────────────────────
#     {
#         "object": "block",
#         "type": "heading_2",
#         "heading_2": {
#             "rich_text": [
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "Heading 2"
#                     }
#                 }
#             ]
#         }
#     },
#
#     # ── Paragraph with bold / italic / bold-italic ───────────────────────────────
#     {
#         "object": "block",
#         "type": "paragraph",
#         "paragraph": {
#             "rich_text": [
#                 # Plain text
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "We can even use "
#                     }
#                 },
#
#                 # **bold**
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "bold"
#                     },
#                     "annotations": {
#                         "bold": True
#                     }
#                 },
#
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": ", "
#                     }
#                 },
#
#                 # *italic*
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "italic"
#                     },
#                     "annotations": {
#                         "italic": True
#                     }
#                 },
#
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": ", or "
#                     }
#                 },
#
#                 # ***bold italic***
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": "bold italic"
#                     },
#                     "annotations": {
#                         "bold": True,
#                         "italic": True
#                     }
#                 },
#
#                 {
#                     "type": "text",
#                     "text": {
#                         "content": " text."
#                     }
#                 }
#             ]
#         }
#     }
# ]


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




