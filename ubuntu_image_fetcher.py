import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

class UbuntuImageFetcher:
    def __init__(self):
        self.download_dir = "Fetched_Images"
        self.downloaded_hashes = set()
        self.create_download_directory()
        self.load_existing_hashes()
    
    def create_download_directory(self):
        try:
            os.makedirs(self.download_dir, exist_ok=True)
            print(f"✓ Community space '{self.download_dir}' is ready")
        except Exception as e:
            print(f"✗ Could not create community space: {e}")
    
    def load_existing_hashes(self):
        try:
            for file in Path(self.download_dir).glob("*.*"):
                if file.is_file():
                    file_hash = self.calculate_file_hash(file)
                    self.downloaded_hashes.add(file_hash)
        except Exception as e:
            print(f"Note: Could not scan existing images: {e}")
    
    def calculate_file_hash(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return None
    
    def calculate_content_hash(self, content):
        return hashlib.md5(content).hexdigest()
    
    def is_safe_url(self, url):
        unsafe_extensions = {'.exe', '.bat', '.sh', '.php', '.html'}
        parsed = urlparse(url)
        path = parsed.path.lower()
        
        if any(path.endswith(ext) for ext in unsafe_extensions):
            return False, "Unsafe file type detected"
        
        if not parsed.scheme in ['http', 'https']:
            return False, "Invalid URL scheme"
        
        return True, "URL appears safe"
    
    def get_safe_filename(self, url, content_type):
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        if not filename or '.' not in filename:
            extension = self.get_extension_from_content_type(content_type)
            filename = f"ubuntu_image_{len(self.downloaded_hashes)}{extension}"
        
        filename = "".join(c for c in filename if c.isalnum() or c in '.-_')
        return filename
    
    def get_extension_from_content_type(self, content_type):
        extension_map = {
            'image/jpeg': '.jpg',
            'image/jpg': '.jpg',
            'image/png': '.png',
            'image/gif': '.gif',
            'image/webp': '.webp',
            'image/svg+xml': '.svg'
        }
        return extension_map.get(content_type, '.jpg')
    
    def validate_http_headers(self, response):
        issues = []
        
        content_type = response.headers.get('Content-Type', '')
        if not content_type.startswith('image/'):
            issues.append(f"Content-Type '{content_type}' may not be an image")
        
        content_length = response.headers.get('Content-Length')
        if content_length:
            size_mb = int(content_length) / (1024 * 1024)
            if size_mb > 50:
                issues.append(f"File size ({size_mb:.1f}MB) seems large for an image")
        
        return issues
    
    def fetch_single_image(self, url):
        print(f"\n🌍 Connecting to the community at: {url}")
        
        is_safe, safety_message = self.is_safe_url(url)
        if not is_safe:
            print(f"✗ Safety concern: {safety_message}")
            return False
        
        try:
            headers = {
                'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Respectful Image Collector)',
                'Accept': 'image/jpeg,image/png,image/gif,image/webp,*/*'
            }
            
            response = requests.get(url, headers=headers, timeout=15, stream=True)
            response.raise_for_status()
            
            header_issues = self.validate_http_headers(response)
            if header_issues:
                print("⚠️  Header warnings:")
                for issue in header_issues:
                    print(f"   - {issue}")
                proceed = input("Continue anyway? (y/n): ").lower().strip()
                if proceed != 'y':
                    print("Download cancelled with respect")
                    return False
            
            content = response.content
            
            content_hash = self.calculate_content_hash(content)
            if content_hash in self.downloaded_hashes:
                print("✓ This image is already part of our community collection")
                return True
            
            filename = self.get_safe_filename(url, response.headers.get('Content-Type', ''))
            filepath = os.path.join(self.download_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(content)
            
            self.downloaded_hashes.add(content_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            print(f"✓ Community collection now has {len(self.downloaded_hashes)} unique images")
            
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Connection timeout - the community member needs more time")
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error {e.response.status_code} - resource unavailable")
        except requests.exceptions.ConnectionError:
            print("✗ Connection failed - cannot reach the community")
        except requests.exceptions.RequestException as e:
            print(f"✗ Network error: {e}")
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
        
        return False
    
    def fetch_multiple_images(self, urls):
        print(f"\n🤝 Preparing to connect with {len(urls)} community members...")
        
        successful = 0
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] ", end="")
            if self.fetch_single_image(url.strip()):
                successful += 1
        
        print(f"\n🎉 Connection summary: {successful}/{len(urls)} successful exchanges")
        return successful

def main():
    print("=" * 60)
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web")
    print("\"I am because we are\" - Ubuntu Philosophy")
    print("=" * 60)
    
    fetcher = UbuntuImageFetcher()
    
    while True:
        print("\nHow would you like to connect with the community?")
        print("1. Share a single image URL")
        print("2. Share multiple image URLs")
        print("3. View our current collection")
        print("4. Exit with gratitude")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            url = input("\nPlease enter the image URL: ").strip()
            if url:
                fetcher.fetch_single_image(url)
            else:
                print("✗ No URL provided")
                
        elif choice == '2':
            print("\nEnter multiple URLs (one per line, empty line to finish):")
            urls = []
            while True:
                url = input().strip()
                if not url:
                    break
                urls.append(url)
            
            if urls:
                fetcher.fetch_multiple_images(urls)
            else:
                print("✗ No URLs provided")
                
        elif choice == '3':
            image_count = len(fetcher.downloaded_hashes)
            print(f"\n📚 Our community collection has {image_count} unique images")
            if image_count > 0:
                print("They are safely stored in the 'Fetched_Images' directory")
                
        elif choice == '4':
            print("\n🙏 Thank you for strengthening our digital community")
            print("Connection strengthened. Community enriched.")
            break
            
        else:
            print("✗ Please choose a valid option (1-4)")

if __name__ == "__main__":
    main()