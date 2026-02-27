"""
Personal Voice - Voice Profile Creator
Create personal voice profile using Azure Personal Voice API
"""

import os
import requests
import json
import time
import sys
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


class PersonalVoiceCreator:
    def __init__(self):
        """Initialize Personal Voice Creator"""
        self.subscription_key = os.getenv('AZURE_SPEECH_KEY')
        self.region = os.getenv('AZURE_SPEECH_REGION', 'eastus')
        print(f"    region is: {self.region}")
        
        if not self.subscription_key:
            raise ValueError("AZURE_SPEECH_KEY environment variable not set")

        self.base_url = f"https://{self.region}.api.cognitive.microsoft.com/customvoice"
        self.api_version = "2024-02-01-preview"

        self.headers = {
            'Ocp-Apim-Subscription-Key': self.subscription_key,
            'Content-Type': 'application/json'
        }

    def create_project(self, project_id, project_name, description="Personal Voice Teaching Project"):
        """Create a project for personal voice"""

        url = f"{self.base_url}/projects/{project_id}?api-version={self.api_version}"

        payload = {
            "kind": "PersonalVoice",
            "description": description,
            "displayName": project_name
        }

        print(f"\n📋 Creating project: {project_name}")
        print(f"   Project ID: {project_id}")

        response = requests.put(url, headers=self.headers, json=payload)

        if response.status_code in [200, 201]:
            print(f"✓ Project created successfully")
            return response.json()
        else:
            print(f"✗ Failed to create project: {response.status_code}")
            print(f"   Response: {response.text}")
            raise Exception(f"Project creation failed: {response.text}")

    def upload_consent(self, project_id, consent_id, consent_audio_path, speaker_name, company_name="Personal"):
        """Upload consent statement"""

        url = f"{self.base_url}/consents/{consent_id}?api-version={self.api_version}"

        print(f"\n🎤 Uploading consent statement")
        print(f"   Consent ID: {consent_id}")
        print(f"   Audio file: {consent_audio_path}")

        # Read audio file
        with open(consent_audio_path, 'rb') as f:
            audio_data = f.read()

        # Prepare multipart form data - Azure requires CompanyName and VoiceTalentName
        files = {
            'projectId': (None, project_id),
            'consentDescription': (None, f"{speaker_name}'s consent for personal voice"),
            'consentName': (None, f"{speaker_name}_consent"),
            'companyName': (None, company_name),  # Required field
            'voiceTalentName': (None, speaker_name),  # Required field
            'locale': (None, 'zh-CN'),
            'audiodata': (os.path.basename(consent_audio_path), audio_data, 'audio/wav')
        }

        # Remove Content-Type header for multipart
        headers = {'Ocp-Apim-Subscription-Key': self.subscription_key}

        response = requests.post(url, headers=headers, files=files)

        if response.status_code in [200, 201]:
            print(f"✓ Consent uploaded successfully")
            result = response.json()
            print(f"   Status: {result.get('status')}")
            return result
        else:
            print(f"✗ Failed to upload consent: {response.status_code}")
            print(f"   Response: {response.text}")
            raise Exception(f"Consent upload failed: {response.text}")

    def create_personal_voice(self, project_id, consent_id, voice_id, audio_files):
        """Create personal voice from audio samples"""

        url = f"{self.base_url}/personalvoices/{voice_id}?api-version={self.api_version}"

        print(f"\n🎙️  Creating personal voice")
        print(f"   Voice ID: {voice_id}")
        print(f"   Number of samples: {len(audio_files)}")

        # Prepare multipart form data
        files = {
            'projectId': (None, project_id),
            'consentId': (None, consent_id)
        }

        # Add all audio files
        audio_data_list = []
        for audio_path in audio_files:
            print(f"   - {os.path.basename(audio_path)}")
            with open(audio_path, 'rb') as f:
                audio_data_list.append(
                    ('audiodata', (os.path.basename(audio_path), f.read(), 'audio/wav'))
                )

        # Combine files dict with audio data
        for audio_tuple in audio_data_list:
            files[audio_tuple[0]] = audio_tuple[1]

        # Remove Content-Type header for multipart
        headers = {'Ocp-Apim-Subscription-Key': self.subscription_key}

        response = requests.post(url, headers=headers, files=files)

        if response.status_code in [200, 201]:
            print(f"✓ Personal voice creation initiated")
            result = response.json()
            print(f"   Status: {result.get('status')}")
            print(f"   Speaker Profile ID: {result.get('speakerProfileId')}")
            return result
        else:
            print(f"✗ Failed to create personal voice: {response.status_code}")
            print(f"   Response: {response.text}")
            raise Exception(f"Personal voice creation failed: {response.text}")

    def get_consent_status(self, consent_id):
        """Check the status of consent processing"""

        url = f"{self.base_url}/consents/{consent_id}?api-version={self.api_version}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get consent status: {response.text}")

    def wait_for_consent_approval(self, consent_id, timeout=600, check_interval=10):
        """Wait for consent to be processed and approved"""

        print(f"\n⏳ Waiting for consent validation...")
        print(f"   (This may take 5-10 minutes)")

        start_time = time.time()

        while time.time() - start_time < timeout:
            status_result = self.get_consent_status(consent_id)
            status = status_result.get('status')
            elapsed = int(time.time() - start_time)

            print(f"   Consent Status: {status} (elapsed: {elapsed}s)")

            if status == 'Succeeded':
                print(f"\n✓ Consent validated successfully!")
                return status_result
            elif status in ['Failed', 'Canceled']:
                failure_reason = status_result.get('properties', {}).get('failureReason', 'Unknown')
                raise Exception(f"Consent validation {status.lower()}: {failure_reason}")

            time.sleep(check_interval)

        raise TimeoutError(f"Consent validation timed out after {timeout} seconds. Try checking status manually.")

    def get_voice_status(self, voice_id):
        """Check the status of personal voice creation"""

        url = f"{self.base_url}/personalvoices/{voice_id}?api-version={self.api_version}"

        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get voice status: {response.text}")

    def wait_for_completion(self, voice_id, timeout=900, check_interval=10):
        """Wait for voice creation to complete"""

        print(f"\n⏳ Waiting for voice creation to complete...")
        print(f"   (This may take 5-15 minutes)")

        start_time = time.time()

        while time.time() - start_time < timeout:
            status_result = self.get_voice_status(voice_id)
            status = status_result.get('status')
            elapsed = int(time.time() - start_time)

            print(f"   Status: {status} (elapsed: {elapsed}s)")

            if status == 'Succeeded':
                print(f"\n✓ Voice creation completed successfully!")
                return status_result
            elif status in ['Failed', 'Canceled']:
                failure_reason = status_result.get('properties', {}).get('failureReason', 'Unknown')
                raise Exception(f"Voice creation {status.lower()}: {failure_reason}")

            time.sleep(check_interval)

        raise TimeoutError(f"Voice creation timed out after {timeout} seconds. Check status manually with get_voice_status()")


def main():
    """Main function to create personal voice profile"""

    print("\n" + "="*60)
    print("Azure Personal Voice - Profile Creator")
    print("="*60)

    try:
        creator = PersonalVoiceCreator()

        # Generate unique IDs
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_id = f"teaching_project_{timestamp}"
        consent_id = f"consent_{timestamp}"
        voice_id = f"teaching_voice_{timestamp}"

        # Get file paths from user
        print("\n📁 File Selection")
        print("="*60)

        speech_folder = Path("/home/zhangna/speech")
        wav_files = list(speech_folder.glob("*.wav"))

        if not wav_files:
            print("✗ No WAV files found in /home/zhangna/speech")
            print("   Please run personal_voice_recorder.py first")
            return

        print("\nAvailable WAV files:")
        for i, f in enumerate(wav_files, 1):
            size_kb = f.stat().st_size / 1024
            print(f"   {i}. {f.name} ({size_kb:.1f} KB)")

        # Find consent file (contains "consent" in name)
        consent_files = [f for f in wav_files if 'consent' in f.name.lower()]

        if not consent_files:
            print("\n✗ No consent file found (should contain 'consent' in filename)")
            return

        consent_path = str(consent_files[0])
        print(f"\n✓ Using consent file: {os.path.basename(consent_path)}")

        # Find voice sample files
        sample_files = [str(f) for f in wav_files if 'sample' in f.name.lower()]

        if len(sample_files) < 1:
            print("\n✗ Need at least 1 voice sample file")
            return

        print(f"✓ Found {len(sample_files)} voice sample(s)")

        # Get speaker name from command line or use default
        if len(sys.argv) > 1:
            speaker_name = sys.argv[1]
        else:
            try:
                speaker_name = input("\n👤 Enter your name (for project metadata): ").strip()
            except EOFError:
                speaker_name = "User"

        if not speaker_name:
            speaker_name = "User"

        # Get company/organization name from command line or use default
        if len(sys.argv) > 2:
            company_name = sys.argv[2]
        else:
            try:
                company_name = input("🏢 Enter company/organization name (press Enter for 'Personal'): ").strip()
            except EOFError:
                company_name = "Personal"

        if not company_name:
            company_name = "Personal"

        # Create project
        project = creator.create_project(
            project_id=project_id,
            project_name=f"{speaker_name}'s Teaching Voice",
            description="Personal voice for Chinese-English teaching scenarios"
        )

        # Upload consent
        consent = creator.upload_consent(
            project_id=project_id,
            consent_id=consent_id,
            consent_audio_path=consent_path,
            speaker_name=speaker_name,
            company_name=company_name
        )

        # Wait for consent to be validated
        creator.wait_for_consent_approval(consent_id)

        # Create personal voice
        voice = creator.create_personal_voice(
            project_id=project_id,
            consent_id=consent_id,
            voice_id=voice_id,
            audio_files=sample_files
        )

        # Wait for completion
        final_result = creator.wait_for_completion(voice_id)

        # Save configuration
        config = {
            'project_id': project_id,
            'consent_id': consent_id,
            'voice_id': voice_id,
            'speaker_profile_id': final_result.get('speakerProfileId'),
            'speaker_name': speaker_name,
            'created_at': datetime.now().isoformat(),
            'region': creator.region
        }

        config_path = speech_folder / "personal_voice_config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, indent=2, fp=f)

        print("\n" + "="*60)
        print("✓ PERSONAL VOICE CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n📝 Configuration saved to: {config_path}")
        print(f"\n🔑 Speaker Profile ID: {config['speaker_profile_id']}")
        print(f"   (Use this ID for speech synthesis)")
        print("\n" + "="*60)
        print("Next step:")
        print("  Run personal_voice_synthesizer.py to generate speech")
        print("="*60)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
