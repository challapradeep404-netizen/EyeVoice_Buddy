
import firebase_admin
from firebase_admin import credentials, firestore, storage
import os
from src.core.logger import logger
from src.core.config_manager import config_manager

class ProfileManager:
    def __init__(self):
        self.db = None
        self.bucket = None
        self.user_id = config_manager.config.user_id
        self.initialized = False
        self.init_firebase()

    def init_firebase(self):
        """Initializes Firebase Admin SDK."""
        cred_path = os.path.join(os.getcwd(), "config", "firebase_config.json")
        
        if not os.path.exists(cred_path):
            logger.warning(f"Firebase credentials not found at {cred_path}. Profile features disabled.")
            return

        try:
            # Check if app is already initialized
            if not firebase_admin._apps:
                cred = credentials.Certificate(cred_path)
                # bucket_name should ideally be in config, but we can try to auto-detect or default
                # For now, we'll assume the user might need to configure the bucket name in settings or we infer it
                # Usually it's project-id.appspot.com
                firebase_admin.initialize_app(cred, {
                    'storageBucket': f'{cred.project_id}.appspot.com' 
                })
            
            self.db = firestore.client()
            self.bucket = storage.bucket()
            self.initialized = True
            logger.info("Firebase ProfileManager initialized successfully.")
            
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}")

    def save_profile(self, data: dict):
        """Saves user profile data (Name, Age, Bio, etc.) to Firestore."""
        if not self.initialized or not self.user_id:
            logger.warning("Firebase not initialized or User ID missing.")
            return False

        try:
            # Update local config if user_id changed or is new
            # For now, we assume user_id is stable or managed by auth logic
            
            doc_ref = self.db.collection('users').document(self.user_id)
            doc_ref.set(data, merge=True)
            logger.info(f"Profile saved for user {self.user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save profile: {e}")
            return False

    def get_profile(self):
        """Retrieves user profile data."""
        if not self.initialized or not self.user_id:
            return {}

        try:
            doc_ref = self.db.collection('users').document(self.user_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return {}
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            return {}

    def upload_avatar(self, image_path):
        """Uploads a profile picture to Firebase Storage and returns the URL."""
        if not self.initialized or not self.user_id:
            return None

        try:
            if not os.path.exists(image_path):
                logger.error("Avatar file not found.")
                return None

            blob_path = f"avatars/{self.user_id}_{os.path.basename(image_path)}"
            blob = self.bucket.blob(blob_path)
            
            logger.info(f"Uploading avatar: {image_path} -> {blob_path}")
            blob.upload_from_filename(image_path)
            blob.make_public()
            
            return blob.public_url
        except Exception as e:
            logger.error(f"Failed to upload avatar: {e}")
            return None

    def sync_settings_to_cloud(self):
        """Backs up local settings.json content to Firestore."""
        if not self.initialized or not self.user_id:
            return

        try:
            settings = config_manager.load_config() # Reload from disk or get current dict
            # We might want to save this as a sub-collection or a field
            self.save_profile({"settings": settings})
            logger.info("Settings synced to cloud.")
        except Exception as e:
            logger.error(f"Failed to sync settings: {e}")

profile_manager = ProfileManager()
