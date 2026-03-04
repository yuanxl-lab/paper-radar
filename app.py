#!/usr/bin/env python3
"""
Paper Radar Web - Direct RSS Feed Aggregator
Fetches latest papers directly from journal RSS feeds
"""

from flask import Flask, render_template, jsonify
from datetime import datetime, timedelta
import yaml
import requests
import time
from typing import List, Dict
import json
from pathlib import Path
import threading
import schedule
import feedparser
import re

app = Flask(__name__)

class PaperRadar:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.papers_cache = []
        self.last_update = None
        self.cache_file = Path("papers_cache.json")

        # RSS Feeds for major journals
        self.rss_feeds = {
            # Nature journals
            'Nature': 'https://www.nature.com/nature.rss',
            'Nature Immunology': 'https://www.nature.com/ni.rss',
            'Nature Medicine': 'https://www.nature.com/nm.rss',
            'Nature Cancer': 'https://www.nature.com/natcancer.rss',
            'Nature Neuroscience': 'https://www.nature.com/neuro.rss',
            'Nature Cell Biology': 'https://www.nature.com/ncb.rss',
            'Nature Biotechnology': 'https://www.nature.com/nbt.rss',
            'Nature Metabolism': 'https://www.nature.com/natmetab.rss',
            'Nature Protocols': 'https://www.nature.com/nprot.rss',
            'Nature Communications': 'https://www.nature.com/ncomms.rss',
            'Nature Chemical Biology': 'https://www.nature.com/nchembio.rss',

            # Cell Press journals
            'Cell': 'https://www.cell.com/cell/current.rss',
            'Cancer Cell': 'https://www.cell.com/cancer-cell/current.rss',
            'Immunity': 'https://www.cell.com/immunity/current.rss',
            'Cell Metabolism': 'https://www.cell.com/cell-metabolism/current.rss',
            'Cell Stem Cell': 'https://www.cell.com/cell-stem-cell/current.rss',
            'Cell Reports Medicine': 'https://www.cell.com/cell-reports-medicine/current.rss',
            'Neuron': 'https://www.cell.com/neuron/current.rss',
            'Molecular Cell': 'https://www.cell.com/molecular-cell/current.rss',
            'Cell Reports': 'https://www.cell.com/cell-reports/current.rss',

            # Science journals
            'Science': 'https://www.science.org/action/showFeed?type=etoc&feed=rss&jc=science',
            'Science Translational Medicine': 'https://www.science.org/action/showFeed?type=etoc&feed=rss&jc=stm',
            'Science Immunology': 'https://www.science.org/action/showFeed?type=etoc&feed=rss&jc=sciimmunol',
            'Science Advances': 'https://www.science.org/action/showFeed?type=etoc&feed=rss&jc=sciadv',

            # Clinical journals
            'New England Journal of Medicine': 'https://www.nejm.org/action/showFeed?type=etoc&feed=rss&jc=nejm',
            'The Lancet': 'https://www.thelancet.com/rssfeed/lancet_current.xml',
            'The Lancet Oncology': 'https://www.thelancet.com/rssfeed/lanonc_current.xml',
            'JAMA': 'https://jamanetwork.com/rss/site_3/17.xml',
            'JAMA Oncology': 'https://jamanetwork.com/rss/site_38/160.xml',
            'Journal of Clinical Oncology': 'https://ascopubs.org/rss/site_5/3.xml',

            # Additional cancer/immunology journals
            'Cancer Discovery': 'https://aacrjournals.org/cancerdiscovery/rss/current.xml',
            'Cancer Research': 'https://aacrjournals.org/cancerres/rss/current.xml',
            'Cancer Immunology Research': 'https://aacrjournals.org/cancerimmunolres/rss/current.xml',
            'Clinical Cancer Research': 'https://aacrjournals.org/clincancerres/rss/current.xml',
            'Journal of Experimental Medicine': 'https://rupress.org/jem/rss/current.xml',
            'Journal of Clinical Investigation': 'https://www.jci.org/rss/latest',
            'PNAS': 'https://www.pnas.org/action/showFeed?type=etoc&feed=rss&jc=pnas',
            'Journal for ImmunoTherapy of Cancer': 'https://jitc.bmj.com/rss/current.xml',

            # Review journals
            'Nature Reviews Cancer': 'https://www.nature.com/nrc.rss',
            'Nature Reviews Clinical Oncology': 'https://www.nature.com/nrclinonc.rss',
            'Nature Reviews Drug Discovery': 'https://www.nature.com/nrd.rss',
            'Nature Reviews Immunology': 'https://www.nature.com/nri.rss',
            'Nature Reviews Neuroscience': 'https://www.nature.com/nrn.rss',
            'Nature Reviews Disease Primers': 'https://www.nature.com/nrdp.rss',
            'Trends in Cancer': 'https://www.cell.com/trends/cancer/current.rss',
            'Trends in Immunology': 'https://www.cell.com/trends/immunology/current.rss',
            'Trends in Neurosciences': 'https://www.cell.com/trends/neurosciences/current.rss',
            'Annual Review of Cancer Biology': 'https://www.annualreviews.org/action/showFeed?type=etoc&feed=rss&jc=cancerbio',
            'Annual Review of Medicine': 'https://www.annualreviews.org/action/showFeed?type=etoc&feed=rss&jc=med',
            'Annual Review of Neuroscience': 'https://www.annualreviews.org/action/showFeed?type=etoc&feed=rss&jc=neuro',
            'Annual Review of Immunology': 'https://www.annualreviews.org/action/showFeed?type=etoc&feed=rss&jc=immunol',
        }

        # Load cache
        self.load_cache()

    def load_cache(self):
        """Load cached paper data"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.papers_cache = data.get('papers', [])
                    self.last_update = data.get('last_update')
            except Exception as e:
                print(f"Error loading cache: {e}")
                self.papers_cache = []

    def save_cache(self):
        """Save paper data to cache"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'papers': self.papers_cache,
                    'last_update': self.last_update
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving cache: {e}")

    def fetch_rss_feed(self, journal_name: str, feed_url: str) -> List[Dict]:
        """Fetch papers from a single RSS feed"""
        papers = []
        try:
            print(f"Fetching {journal_name}...")
            feed = feedparser.parse(feed_url)

            for entry in feed.entries[:20]:  # Limit to 20 most recent
                # Extract title
                title = entry.get('title', 'No title')

                # Extract authors
                authors = []
                if 'authors' in entry:
                    authors = [a.get('name', '') for a in entry.authors]
                elif 'author' in entry:
                    authors = [entry.author]
                authors_str = ', '.join(authors) if authors else 'Authors not available'

                # Extract abstract/summary
                abstract = entry.get('summary', entry.get('description', ''))
                # Clean HTML tags from abstract
                if abstract:
                    abstract = re.sub('<[^<]+?>', '', abstract)
                    abstract = abstract.strip()
                    if len(abstract) > 200:
                        abstract = abstract[:200] + '...'

                # Extract publication date
                pub_date = entry.get('published', entry.get('updated', ''))
                date_str = ''
                if pub_date:
                    try:
                        parsed_date = feedparser._parse_date(pub_date)
                        if parsed_date:
                            date_str = datetime(*parsed_date[:6]).strftime('%Y-%m-%d')
                    except:
                        date_str = pub_date[:10] if len(pub_date) >= 10 else pub_date

                # Extract URL (direct link to journal article)
                url = entry.get('link', '')

                # Extract DOI if available
                doi = ''
                if 'prism_doi' in entry:
                    doi = entry.prism_doi
                elif 'dc_identifier' in entry:
                    doi = entry.dc_identifier

                papers.append({
                    'title': title,
                    'authors': authors_str,
                    'journal': journal_name,
                    'abstract': abstract,
                    'url': url,  # Direct link to journal
                    'date': date_str,
                    'doi': doi,
                    'source': 'RSS'
                })

            time.sleep(0.5)  # Be polite to servers

        except Exception as e:
            print(f"Error fetching {journal_name}: {e}")

        return papers

    def fetch_all_papers(self) -> List[Dict]:
        """Fetch papers from all RSS feeds"""
        all_papers = []

        for journal_name, feed_url in self.rss_feeds.items():
            papers = self.fetch_rss_feed(journal_name, feed_url)
            all_papers.extend(papers)

        return all_papers

    def filter_relevant_papers(self, papers: List[Dict]) -> List[Dict]:
        """Filter papers relevant to research interests"""
        # Only use primary keywords for filtering AND display
        primary_keywords = self.config['keywords']['primary']
        # Use secondary keywords only for filtering, not for display
        secondary_keywords = self.config['keywords'].get('secondary', [])
        all_keywords = primary_keywords + secondary_keywords

        relevant_papers = []
        for paper in papers:
            # Skip corrections, errata, etc.
            title_lower = paper['title'].lower()
            if any(skip_word in title_lower for skip_word in ['correction', 'erratum', 'retraction', 'corrigendum']):
                continue

            text = f"{paper['title']} {paper['abstract']}".lower()
            matched_primary_keywords = []
            relevance_score = 0

            # Check all keywords for filtering
            for kw in all_keywords:
                if kw.lower() in text:
                    relevance_score += 1
                    # Only save primary keywords for display
                    if kw in primary_keywords:
                        matched_primary_keywords.append(kw)

            if relevance_score > 0:
                paper['relevance_score'] = relevance_score
                paper['matched_keywords'] = matched_primary_keywords  # Only primary keywords
                relevant_papers.append(paper)

        # Sort by relevance
        relevant_papers.sort(key=lambda x: x['relevance_score'], reverse=True)

        # Remove duplicates based on title
        seen_titles = set()
        unique_papers = []
        for paper in relevant_papers:
            title_lower = paper['title'].lower()
            if title_lower not in seen_titles:
                seen_titles.add(title_lower)
                unique_papers.append(paper)

        return unique_papers

    def update_papers(self):
        """Update paper data from RSS feeds"""
        print(f"Starting paper update... {datetime.now()}")
        try:
            papers = self.fetch_all_papers()
            print(f"Fetched {len(papers)} papers from RSS feeds")

            filtered_papers = self.filter_relevant_papers(papers)
            print(f"Found {len(filtered_papers)} relevant papers")

            self.papers_cache = filtered_papers
            self.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_cache()

            print(f"Update complete: {len(filtered_papers)} papers")
        except Exception as e:
            print(f"Error updating papers: {e}")

# Global PaperRadar instance
radar = PaperRadar()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/papers')
def get_papers():
    """Get papers data API"""
    return jsonify({
        'papers': radar.papers_cache,
        'last_update': radar.last_update,
        'total': len(radar.papers_cache)
    })

@app.route('/api/update')
def trigger_update():
    """Manually trigger update"""
    threading.Thread(target=radar.update_papers).start()
    return jsonify({'status': 'updating'})

def run_scheduler():
    """Run scheduled tasks"""
    schedule.every().day.at("08:00").do(radar.update_papers)

    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == '__main__':
    # Update on first launch if no cache
    if not radar.papers_cache:
        print("First launch - fetching papers from RSS feeds...")
        radar.update_papers()

    # Start scheduler thread
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    # Start Flask app
    print("\n===========================================")
    print("Paper Radar Web is running!")
    print("Open in browser: http://localhost:8080")
    print("===========================================\n")

    app.run(host='0.0.0.0', port=8080, debug=False)
