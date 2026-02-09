import requests
from requests.auth import HTTPBasicAuth
from bs4 import BeautifulSoup

from .base import BaseProvider



class DevopsProvider(BaseProvider):
    
    def __init__(self):
        import os
        from dotenv import load_dotenv

        load_dotenv()

        organization = os.getenv('organization')
        project = os.getenv('project')
        pat = os.getenv('pat')
        
        self.organization = organization
        self.project = project
        self.pat = pat
        
        self.auth = HTTPBasicAuth('', self.pat)
    
    
    def fetch_work_item(self, work_item_id : int):
        
        work_item_id_str = str(work_item_id)
        details_url = f"https://dev.azure.com/{self.organization}/_apis/wit/workitems?ids={work_item_id_str}&api-version=6.0"
        
        resp = requests.get(details_url, auth=self.auth)
        resp.raise_for_status()
        
        return resp.json()['value'][0]
        
        
    def clean_multiline_fields(self, work_item):
        """
        change HTML into text, and collect attachments
        """
        
        # cleaned_fields = {}
        attached_links = []
        
        fields = work_item['fields']
        formats = work_item.get('multilineFieldsFormat', {})
        
        for field_name, fmt in formats.items():
            raw_value = fields.get(field_name)
            if not raw_value:
                continue
            
            if fmt == 'html':
                text, links = self._html_to_text_and_links(raw_value)
                work_item['fields'][field_name] = text
                attached_links.extend(links)
            else:
                pass
            
        return work_item, attached_links
    
       
    def _html_to_text_and_links(self, html: str):
        soup = BeautifulSoup(html, 'html.parser')
        
        links = []
        
        # extract images
        for img in soup.find_all('img'):
            src = img.get('src')
            if src:
                links.append({'type': 'image', 'url': src})
            img.decompose()

        # extract links
        for a in soup.find_all('a'):
            href = a.get("href")
            if href:
                if "sharepoint" in href.lower():
                    links.append({"type":"sharepoint", "url":href})
                else:
                    links.append({"type":"other", "url":href})
        
        text = soup.get_text(separator="\n")
        text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        
        return text, links
    
    def handle_attachments(self, links):
        
        return None # todo: download images and sharepoint files, organized into *defined* format
        
    def build_context(self, raw_work_item):
        
        cleaned_work_item, attachment_links = self.clean_multiline_fields(raw_work_item)
        fields = cleaned_work_item['fields']
        attachment_docs = self.handle_attachments(attachment_links)
        
        return {
            "meta": {
                "source": "azure_devops",
                "work_item_id": raw_work_item["id"],
                "rev": raw_work_item["rev"],
                "url": raw_work_item["url"]
            },

            "entities": {
                "ticket": {
                    "id": raw_work_item["id"],
                    "title": fields.get("System.Title"),
                    "state": fields.get("System.State"),
                    "assigned_to": fields.get("System.AssignedTo", {}).get("displayName"),
                    "created_date": fields.get("System.CreatedDate"),
                    "product_group": fields.get("Custom.PT"),
                    "product_family": fields.get("Custom.ProductName"),
                    "qc_number": fields.get("Custom.QLNumber"),
                    "8d_leader": fields.get("Custom.8DLeader"),
                    "esclation": fields.get("Custom.CustomerEscalation"),
                    
                }
            },

            "documents": {
                "fields": {
                    "description": [
                    {
                        "doc_id": "desc_1",
                        "source_type": "field",
                        "field_name": "System.Description",
                        "text": fields.get("System.Description"),
                    }
                    ],
                    "rca": [
                    {
                        "doc_id": "rca_1",
                        "source_type": "field",
                        "field_name": "Custom.RootCauseandActionPlan",
                        "text": fields.get("Custom.RootCauseandActionPlan"),
                    }
                    ]
                },
                "attachments": attachment_docs
            },

            "derived": {}
        }

        
        
    def fetch(self, params: dict) -> dict:
        work_item_id = params["work_item_id"]
        
        raw = self.fetch_work_item(work_item_id)
        return self.build_context(raw)
        

        
        


if __name__ == '__main__':
    
    devops = DevopsProvider()