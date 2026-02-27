"""
Automatic cleanup of old projects
Keeps only the latest successful project and trial project
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()


def delete_project(project_id, subscription_key, region):
    """Delete a project"""
    base_url = f"https://{region}.api.cognitive.microsoft.com/customvoice"
    api_version = "2024-02-01-preview"
    url = f"{base_url}/projects/{project_id}?api-version={api_version}"

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/json'
    }

    response = requests.delete(url, headers=headers)
    return response.status_code == 204


def list_projects(subscription_key, region):
    """Get all projects"""
    base_url = f"https://{region}.api.cognitive.microsoft.com/customvoice"
    api_version = "2024-02-01-preview"
    url = f"{base_url}/projects?api-version={api_version}"

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/json'
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        result = response.json()
        return result.get('value', [])
    else:
        raise Exception(f"Failed to list projects: {response.status_code}")


def main():
    """Automatically clean up old projects"""

    subscription_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION', 'westus2')

    if not subscription_key:
        print("✗ Error: AZURE_SPEECH_KEY environment variable not set")
        return

    print("=" * 80)
    print("Azure Speech Services - Automatic Project Cleanup")
    print(f"Region: {region}")
    print("=" * 80)
    print()

    try:
        # Get all projects
        projects = list_projects(subscription_key, region)

        if not projects:
            print("No projects found.")
            return

        # Projects to keep
        current_project_id = "teaching_project_20251211_224846"  # Latest successful
        trial_project_id = "8001fcd3-5b10-4891-8592-5876723f2ffe"  # Default Trial Project

        keep_ids = {current_project_id, trial_project_id}

        print(f"Found {len(projects)} project(s)")
        print(f"\nProjects to KEEP:")
        print(f"  ✓ {current_project_id} (Current working project)")
        print(f"  ✓ {trial_project_id} (Default Trial Project)")
        print()

        # Find projects to delete
        to_delete = [p for p in projects if p.get('id') not in keep_ids]

        if not to_delete:
            print("No old projects to clean up.")
            return

        print(f"Projects to DELETE ({len(to_delete)}):")
        for project in to_delete:
            print(f"  ✗ {project.get('displayName')} ({project.get('id')})")
        print()

        print("Starting deletion...")
        print()

        deleted_count = 0
        failed_count = 0

        for project in to_delete:
            project_id = project.get('id')
            project_name = project.get('displayName')

            print(f"Deleting: {project_name[:30]}... ", end='', flush=True)

            if delete_project(project_id, subscription_key, region):
                print("✓ Deleted")
                deleted_count += 1
            else:
                print("✗ Failed")
                failed_count += 1

        print()
        print("=" * 80)
        print("Cleanup Summary")
        print("=" * 80)
        print(f"Total projects found: {len(projects)}")
        print(f"Projects kept: {len(keep_ids)}")
        print(f"Projects deleted: {deleted_count}")
        if failed_count > 0:
            print(f"Failed deletions: {failed_count}")
        print()
        print("✓ Cleanup completed!")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
