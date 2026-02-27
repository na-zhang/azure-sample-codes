"""
Cleanup old/failed Azure Speech projects
IMPORTANT: This will DELETE projects permanently!
"""

import os
import requests
import json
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

    if response.status_code == 204:
        return True
    else:
        print(f"   ✗ Failed to delete: {response.status_code} - {response.text}")
        return False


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


def cleanup_old_projects():
    """Clean up old projects (except the latest successful one)"""

    subscription_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION', 'westus2')

    if not subscription_key:
        print("✗ Error: AZURE_SPEECH_KEY environment variable not set")
        return

    print("=" * 80)
    print("Azure Speech Services - Project Cleanup")
    print(f"Region: {region}")
    print("=" * 80)
    print()

    try:
        # Get all projects
        projects = list_projects(subscription_key, region)

        if not projects:
            print("No projects found.")
            return

        # Find your current working project (the one with successful voice)
        # Based on your output: teaching_project_20251211_224846
        current_project_id = "teaching_project_20251211_224846"
        trial_project_id = "8001fcd3-5b10-4891-8592-5876723f2ffe"  # Default Trial Project

        print(f"Found {len(projects)} project(s)")
        print(f"Current working project: {current_project_id}")
        print(f"Keeping trial project: {trial_project_id}")
        print()

        # Show projects to delete (exclude current and trial project)
        to_delete = []
        for project in projects:
            project_id = project.get('id')
            if project_id != current_project_id and project_id != trial_project_id:
                to_delete.append(project)

        if not to_delete:
            print("No old projects to clean up.")
            return

        print(f"Projects to delete ({len(to_delete)}):")
        for i, project in enumerate(to_delete, 1):
            print(f"  {i}. {project.get('displayName')} ({project.get('id')})")
            print(f"     Created: {project.get('createdDateTime')}")
            print(f"     Kind: {project.get('kind')}")

        print()
        print("⚠️  WARNING: This will PERMANENTLY delete these projects!")
        print()

        # Ask for confirmation
        confirm = input("Type 'DELETE' to confirm deletion (or anything else to cancel): ")

        if confirm.strip() != "DELETE":
            print("Canceled. No projects were deleted.")
            return

        print()
        print("Deleting projects...")

        deleted_count = 0
        for project in to_delete:
            project_id = project.get('id')
            project_name = project.get('displayName')

            print(f"  Deleting: {project_name} ({project_id})...")

            if delete_project(project_id, subscription_key, region):
                print(f"    ✓ Deleted successfully")
                deleted_count += 1
            else:
                print(f"    ✗ Failed to delete")

        print()
        print("=" * 80)
        print(f"Cleanup completed: {deleted_count}/{len(to_delete)} projects deleted")
        print("=" * 80)

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


def list_all_and_prompt():
    """List all projects and let user choose which to delete"""

    subscription_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION', 'westus2')

    if not subscription_key:
        print("✗ Error: AZURE_SPEECH_KEY environment variable not set")
        return

    print("=" * 80)
    print("Azure Speech Services - Interactive Project Cleanup")
    print(f"Region: {region}")
    print("=" * 80)
    print()

    try:
        projects = list_projects(subscription_key, region)

        if not projects:
            print("No projects found.")
            return

        print(f"All projects ({len(projects)}):\n")

        for i, project in enumerate(projects, 1):
            print(f"{i}. {project.get('displayName')}")
            print(f"   ID: {project.get('id')}")
            print(f"   Kind: {project.get('kind')}")
            print(f"   Created: {project.get('createdDateTime')}")
            print()

        print("=" * 80)
        print("⚠️  Your current working project: teaching_project_20251211_224846")
        print("    (This has the successful voice with Speaker Profile ID)")
        print("=" * 80)
        print()

        choice = input("Do you want to delete old projects? (y/n): ")

        if choice.lower() == 'y':
            cleanup_old_projects()

    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    list_all_and_prompt()
