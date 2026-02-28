#!/usr/bin/env python3
"""
Talk Python FM Podcast Downloader

This script downloads podcast episodes from https://talkpython.fm/episodes/all
It scrapes the episode list and downloads the audio files to a local directory.
"""

import requests
import re
import os
import sys
from urllib.parse import urljoin, urlparse
from pathlib import Path
import time
from typing import List, Dict, Optional
import argparse
from tqdm import tqdm

class TalkPythonDownloader:
    def __init__(self, download_dir: str = "talkpython_podcasts", max_episodes: Optional[int] = None):
        self.base_url = "https://talkpython.fm"
        self.episodes_url = "https://talkpython.fm/episodes/all"
        self.download_dir = Path(download_dir)
        self.max_episodes = max_episodes
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Create download directory
        self.download_dir.mkdir(exist_ok=True)
        
    def get_episode_list(self) -> List[Dict[str, str]]:
        """Scrape the episode list from the archive page"""
        print("Fetching episode list...")
        
        try:
            response = self.session.get(self.episodes_url)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching episode list: {e}")
            return []
        
        # Extract episode links using regex
        # Pattern matches: <a href="/episodes/show/number/title">title</a>
        episode_pattern = r'<a href="(/episodes/show/\d+/[^"]*)"[^>]*>([^<]+)</a>'
        matches = re.findall(episode_pattern, response.text)
        
        episodes = []
        for relative_url, title in matches:
            # Skip non-episode links
            if not relative_url.startswith('/episodes/show/'):
                continue
                
            episode_url = urljoin(self.base_url, relative_url)
            
            # Extract episode number from URL
            number_match = re.search(r'/episodes/show/(\d+)', relative_url)
            episode_number = number_match.group(1) if number_match else "unknown"
            
            episodes.append({
                'title': title,
                'url': episode_url,
                'number': episode_number,
                'relative_url': relative_url
            })
        
        # Sort by episode number (descending to get newest first)
        episodes.sort(key=lambda x: int(x['number']) if x['number'].isdigit() else 0, reverse=True)
        
        # Limit episodes if specified
        if self.max_episodes:
            episodes = episodes[:self.max_episodes]
        
        print(f"Found {len(episodes)} episodes")
        return episodes
    
    def get_download_link(self, episode_url: str) -> Optional[str]:
        """Get the download link for a specific episode"""
        try:
            response = self.session.get(episode_url)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching episode page {episode_url}: {e}")
            return None
        
        # Look for download link pattern
        # Pattern matches: href="/episodes/download/number/title.mp3" (with or without query params)
        download_patterns = [
            r'href="(/episodes/download/\d+/[^"]*\.mp3[^"]*)"',
            r'src="(/episodes/download/\d+/[^"]*\.mp3[^"]*)"',
            r'"(/episodes/download/\d+/[^"]*\.mp3[^"]*)"'
        ]
        
        for pattern in download_patterns:
            matches = re.findall(pattern, response.text)
            if matches:
                return urljoin(self.base_url, matches[0])
        
        return None
    
    def sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe file system usage"""
        # Remove or replace invalid characters
        invalid_chars = r'[<>:"/\\|?*]'
        filename = re.sub(invalid_chars, '_', filename)
        
        # Remove "Talk Python To Me Podcast" if present
        filename = filename.replace('Talk Python To Me Podcast', '').strip()
        
        # Replace multiple spaces/hyphens with single underscore
        filename = re.sub(r'[-\s]+', '_', filename)
        
        # Limit length
        if len(filename) > 200:
            filename = filename[:200]
        
        return filename
    
    def download_episode(self, episode: Dict[str, str]) -> bool:
        """Download a single episode"""
        print(f"Processing episode #{episode['number']}: {episode['title']}")
        
        # Get download link
        download_url = self.get_download_link(episode['url'])
        if not download_url:
            print(f"  Could not find download link for episode {episode['number']}")
            return False
        
        # Create filename with leading zeros
        episode_num = episode['number'].zfill(3)  # 3-digit format with leading zeros
        filename = f"Episode_{episode_num}_{self.sanitize_filename(episode['title'])}.mp3"
        filepath = self.download_dir / filename
        
        # Check if file already exists
        if filepath.exists():
            print(f"  File already exists: {filename}")
            return True
        
        print(f"  Downloading: {filename}")
        
        try:
            # Download the file
            response = self.session.get(download_url, stream=True)
            response.raise_for_status()
            
            # Get file size for progress tracking
            total_size = int(response.headers.get('content-length', 0))
            
            # Download with progress bar
            with open(filepath, 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=filename[:30], leave=False) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            
            print(f"  ✓ Completed: {filename}")
            return True
            
        except requests.RequestException as e:
            print(f"  Error downloading episode {episode['number']}: {e}")
            # Remove partial file
            if filepath.exists():
                filepath.unlink()
            return False
    
    def download_selected(self, episodes: List[Dict[str, str]]) -> None:
        """Download selected episodes"""
        if not episodes:
            print("No episodes selected!")
            return
        
        print(f"\nStarting download of {len(episodes)} episodes to {self.download_dir}")
        print("Press Ctrl+C to stop\n")
        
        successful = 0
        failed = 0
        failed_episodes = []
        
        try:
            for i, episode in enumerate(episodes, 1):
                print(f"\n[{i}/{len(episodes)}] ", end="")
                
                if self.download_episode(episode):
                    successful += 1
                else:
                    failed += 1
                    failed_episodes.append(episode)
                
                # Small delay to be respectful to the server
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\nDownload interrupted by user")
        
        print(f"\n\nDownload complete!")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        
        if failed_episodes:
            print(f"\nFailed episodes:")
            for episode in failed_episodes:
                print(f"  - Episode #{episode['number']}: {episode['title']}")
        
        print(f"\nFiles saved to: {self.download_dir.absolute()}")

    def download_all(self) -> None:
        """Download all episodes"""
        episodes = self.get_episode_list()
        
        if not episodes:
            print("No episodes found!")
            return
        
        print(f"\nStarting download of {len(episodes)} episodes to {self.download_dir}")
        print("Press Ctrl+C to stop\n")
        
        successful = 0
        failed = 0
        
        try:
            for i, episode in enumerate(episodes, 1):
                print(f"\n[{i}/{len(episodes)}] ", end="")
                
                if self.download_episode(episode):
                    successful += 1
                else:
                    failed += 1
                
                # Small delay to be respectful to the server
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\nDownload interrupted by user")
        
        print(f"\n\nDownload complete!")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Files saved to: {self.download_dir.absolute()}")

def main():
    parser = argparse.ArgumentParser(description="Download Talk Python FM podcast episodes")
    parser.add_argument(
        "--dir", "-d",
        default="talkpython_podcasts",
        help="Download directory (default: talkpython_podcasts)"
    )
    parser.add_argument(
        "--max", "-m",
        type=int,
        help="Maximum number of episodes to download (newest first)"
    )
    parser.add_argument(
        "--range", "-r",
        help="Episode range (e.g., '1-20' or '5' for first 5)"
    )
    parser.add_argument(
        "--latest", "-l",
        type=int,
        help="Download latest N episodes"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Interactive episode selection menu"
    )
    
    args = parser.parse_args()
    
    # Handle interactive mode
    if args.interactive:
        interactive_download()
        return
    
    downloader = TalkPythonDownloader(download_dir=args.dir, max_episodes=args.max)
    
    # Handle different selection options
    if args.range:
        episodes = downloader.get_episode_list()
        if '-' in args.range:
            start, end = map(int, args.range.split('-'))
            selected_episodes = episodes[start-1:end]
        else:
            count = int(args.range)
            selected_episodes = episodes[:count]
        downloader.download_selected(selected_episodes)
    elif args.latest:
        episodes = downloader.get_episode_list()
        selected_episodes = episodes[-args.latest:]
        downloader.download_selected(selected_episodes)
    else:
        downloader.download_all()

def interactive_download():
    """Interactive episode selection menu"""
    while True:
        print("\n" + "="*50)
        print("TALK PYTHON FM PODCAST DOWNLOADER")
        print("="*50)
        print("1. Download first 5 episodes (for testing)")
        print("2. Download first 10 episodes")
        print("3. Download first 25 episodes")
        print("4. Download custom range (e.g., 1-20)")
        print("5. Download all episodes")
        print("6. Download latest N episodes")
        print("0. Exit")
        print("="*50)
        
        while True:
            try:
                choice = input("Enter your choice (0-6): ").strip()
                if choice == '0':
                    print("Exiting...")
                    return
                elif choice in ['1', '2', '3', '4', '5', '6']:
                    break
                else:
                    print("Invalid choice. Please enter a number between 0 and 6.")
            except KeyboardInterrupt:
                print("\nExiting...")
                return
        
        downloader = TalkPythonDownloader()
        episodes = downloader.get_episode_list()
        
        if choice == '1':
            selected = episodes[:5]
        elif choice == '2':
            selected = episodes[:10]
        elif choice == '3':
            selected = episodes[:25]
        elif choice == '4':
            while True:
                try:
                    range_input = input("Enter episode range (e.g., 1-20 or 5): ").strip()
                    if '-' in range_input:
                        start, end = map(int, range_input.split('-'))
                        if start >= 1 and end >= start:
                            selected = episodes[start-1:end]
                            break
                        else:
                            print("Invalid range. Start must be >= 1 and end must be >= start.")
                    else:
                        num = int(range_input)
                        if num >= 1:
                            selected = episodes[:num]
                            break
                        else:
                            print("Please enter a positive number.")
                except ValueError:
                    print("Invalid input. Please enter a range like '1-20' or a single number like '10'.")
        elif choice == '5':
            selected = episodes
        elif choice == '6':
            while True:
                try:
                    count = int(input("Enter number of latest episodes to download: ").strip())
                    if count >= 1:
                        selected = episodes[-count:]
                        break
                    else:
                        print("Please enter a positive number.")
                except ValueError:
                    print("Invalid input. Please enter a positive number.")
        
        downloader.download_selected(selected)
        
        # Ask if user wants to continue
        print("\n" + "="*50)
        while True:
            try:
                continue_choice = input("Do you want to download more episodes? (y/n): ").strip().lower()
                if continue_choice in ['n', 'no', 'exit', 'quit']:
                    print("Goodbye!")
                    return
                elif continue_choice in ['y', 'yes']:
                    break
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
            except KeyboardInterrupt:
                print("\nGoodbye!")
                return

if __name__ == "__main__":
    main()
