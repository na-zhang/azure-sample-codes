"""
List all projects in Azure Speech Services account
"""

import os
import requests
import json
from dotenv import load_dotenv
from tabulate import tabulate

load_dotenv()


class AzureSpeechProjectManager:
    def __init__(self):
        """Initialize Azure Speech API client"""
        self.subscription_key = os.getenv('AZURE_SPEECH_KEY')
        self.region = os.getenv('AZURE_SPEECH_REGION', 'eastus')

        if not self.subscription_key:
            raise ValueError("AZURE_SPEECH_KEY environment variable not set")

        self.base_url = f"https://{self.region}.api.cognitive.microsoft.com/customvoice"
        self.api_version = "2024-02-01-preview"

        self.headers = {
            'Ocp-Apim-Subscription-Key': self.subscription_key,
            'Content-Type': 'application/json'
        }

    def list_projects(self, project_kind=None):
        """List all projects in the account

        Args:
            project_kind: Filter by kind ('PersonalVoice', 'ProfessionalVoice', or None for all)
        """
        url = f"{self.base_url}/projects?api-version={self.api_version}"

        if project_kind:
            url += f"&kind={project_kind}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            result = response.json()
            return result.get('value', [])
        else:
            raise Exception(f"Failed to list projects: {response.status_code} - {response.text}")

    def get_project_details(self, project_id):
        """Get detailed information about a specific project"""
        url = f"{self.base_url}/projects/{project_id}?api-version={self.api_version}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get project details: {response.status_code} - {response.text}")

    def list_consents(self, project_id=None):
        """List all consent statements"""
        url = f"{self.base_url}/consents?api-version={self.api_version}"

        if project_id:
            url += f"&projectId={project_id}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            result = response.json()
            return result.get('value', [])
        else:
            raise Exception(f"Failed to list consents: {response.status_code} - {response.text}")

    def list_personal_voices(self, project_id=None):
        """List all personal voices"""
        url = f"{self.base_url}/personalvoices?api-version={self.api_version}"

        if project_id:
            url += f"&projectId={project_id}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            result = response.json()
            return result.get('value', [])
        else:
            raise Exception(f"Failed to list personal voices: {response.status_code} - {response.text}")

    def delete_project(self, project_id):
        """Delete a project"""
        url = f"{self.base_url}/projects/{project_id}?api-version={self.api_version}"

        response = requests.delete(url, headers=self.headers)

        if response.status_code == 204:
            return True
        else:
            raise Exception(f"Failed to delete project: {response.status_code} - {response.text}")


def main():
    """Main function to list and display projects"""

    print("=" * 80)
    print("Azure Speech Services - Project Manager")
    print(f"Region: {os.getenv('AZURE_SPEECH_REGION', 'eastus')}")
    print("=" * 80)
    print()

    try:
        manager = AzureSpeechProjectManager()

        # List all projects
        print("📋 Listing all projects...")
        print()
        projects = manager.list_projects()

        if not projects:
            print("No projects found in your account.")
            return

        # Display projects in table format
        project_data = []
        for project in projects:
            project_data.append([
                project.get('id', 'N/A'),
                project.get('displayName', 'N/A'),
                project.get('kind', 'N/A'),
                project.get('status', 'N/A'),
                project.get('createdDateTime', 'N/A')[:10] if project.get('createdDateTime') else 'N/A'
            ])

        headers = ["Project ID", "Display Name", "Kind", "Status", "Created"]
        print(tabulate(project_data, headers=headers, tablefmt="grid"))
        print(f"\nTotal projects: {len(projects)}")
        print()

        # List Personal Voice projects specifically
        print("=" * 80)
        print("🎤 Personal Voice Projects")
        print("=" * 80)
        print()

        pv_projects = [p for p in projects if p.get('kind') == 'PersonalVoice']

        if pv_projects:
            for project in pv_projects:
                project_id = project.get('id')
                print(f"Project: {project.get('displayName')}")
                print(f"  ID: {project_id}")
                print(f"  Status: {project.get('status')}")
                print(f"  Created: {project.get('createdDateTime')}")
                print(f"  Description: {project.get('description', 'N/A')}")

                # List consents for this project
                print(f"\n  📝 Consents:")
                consents = manager.list_consents(project_id)
                if consents:
                    for consent in consents:
                        print(f"    - ID: {consent.get('id')}")
                        print(f"      Status: {consent.get('status')}")
                        print(f"      Voice Talent: {consent.get('voiceTalentName', 'N/A')}")
                else:
                    print("    No consents found")

                # List personal voices for this project
                print(f"\n  🎙️  Personal Voices:")
                voices = manager.list_personal_voices(project_id)
                if voices:
                    for voice in voices:
                        print(f"    - ID: {voice.get('id')}")
                        print(f"      Status: {voice.get('status')}")
                        print(f"      Speaker Profile ID: {voice.get('speakerProfileId', 'N/A')}")
                else:
                    print("    No personal voices found")

                print()
        else:
            print("No Personal Voice projects found.")

        # Summary
        print("=" * 80)
        print("Summary")
        print("=" * 80)
        print(f"Total Projects: {len(projects)}")
        print(f"Personal Voice Projects: {len(pv_projects)}")

        # List all consents
        all_consents = manager.list_consents()
        print(f"Total Consents: {len(all_consents)}")

        # List all personal voices
        all_voices = manager.list_personal_voices()
        print(f"Total Personal Voices: {len(all_voices)}")

        # Show speaker profile IDs
        if all_voices:
            print("\n🔑 Speaker Profile IDs:")
            for voice in all_voices:
                if voice.get('speakerProfileId'):
                    print(f"  - {voice.get('speakerProfileId')} ({voice.get('id')})")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
