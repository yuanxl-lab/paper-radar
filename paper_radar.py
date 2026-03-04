#!/usr/bin/env python3
"""
Paper Radar - 自动化论文追踪系统
为 Dr. Yuan 定制的每日文献监控工具
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
import yaml
import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
from typing import List, Dict
import json

class PaperRadar:
    def __init__(self, config_path: str = "config.yaml"):
        """初始化 Paper Radar"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.papers = []
        self.today = datetime.now().strftime("%Y-%m-%d")

    def fetch_pubmed_papers(self) -> List[Dict]:
        """从 PubMed 获取最新论文"""
        base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        papers = []

        # 构建搜索查询
        keywords = self.config['keywords']['primary']
        journals = []
        for category in self.config['journals'].values():
            journals.extend(category)

        # 搜索昨天发表的文章
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y/%m/%d")
        today = datetime.now().strftime("%Y/%m/%d")

        for keyword in keywords:
            # 构建查询字符串
            journal_query = " OR ".join([f'"{j}"[Journal]' for j in journals[:10]])  # 限制查询复杂度
            query = f'({keyword}) AND ({journal_query}) AND ("{yesterday}"[PDAT] : "{today}"[PDAT])'

            # 搜索
            search_url = f"{base_url}esearch.fcgi"
            params = {
                'db': 'pubmed',
                'term': query,
                'retmax': 50,
                'retmode': 'json'
            }

            try:
                response = requests.get(search_url, params=params, timeout=10)
                data = response.json()
                id_list = data.get('esearchresult', {}).get('idlist', [])

                if id_list:
                    # 获取详细信息
                    fetch_url = f"{base_url}efetch.fcgi"
                    fetch_params = {
                        'db': 'pubmed',
                        'id': ','.join(id_list),
                        'retmode': 'xml'
                    }

                    detail_response = requests.get(fetch_url, params=fetch_params, timeout=10)
                    papers.extend(self._parse_pubmed_xml(detail_response.text))

                time.sleep(0.5)  # 遵守 NCBI API 限制

            except Exception as e:
                print(f"获取 PubMed 数据时出错 ({keyword}): {e}")
                continue

        return papers

    def _parse_pubmed_xml(self, xml_text: str) -> List[Dict]:
        """解析 PubMed XML 响应"""
        papers = []
        soup = BeautifulSoup(xml_text, 'xml')

        for article in soup.find_all('PubmedArticle'):
            try:
                title_elem = article.find('ArticleTitle')
                title = title_elem.text if title_elem else "No title"

                abstract_elem = article.find('AbstractText')
                abstract = abstract_elem.text if abstract_elem else "No abstract available"

                journal_elem = article.find('Title')
                journal = journal_elem.text if journal_elem else "Unknown journal"

                pmid_elem = article.find('PMID')
                pmid = pmid_elem.text if pmid_elem else ""

                authors = []
                author_list = article.find('AuthorList')
                if author_list:
                    for author in author_list.find_all('Author')[:3]:  # 只取前3位作者
                        lastname = author.find('LastName')
                        forename = author.find('ForeName')
                        if lastname:
                            name = lastname.text
                            if forename:
                                name = f"{forename.text} {name}"
                            authors.append(name)

                papers.append({
                    'title': title,
                    'authors': authors,
                    'journal': journal,
                    'abstract': abstract[:500] + "..." if len(abstract) > 500 else abstract,
                    'pmid': pmid,
                    'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
                    'source': 'PubMed'
                })
            except Exception as e:
                print(f"解析文章时出错: {e}")
                continue

        return papers

    def filter_relevant_papers(self, papers: List[Dict]) -> List[Dict]:
        """筛选与研究方向相关的论文"""
        all_keywords = (self.config['keywords']['primary'] +
                       self.config['keywords']['secondary'])

        relevant_papers = []
        for paper in papers:
            text = f"{paper['title']} {paper['abstract']}".lower()

            # 检查是否包含关键词
            relevance_score = sum(1 for kw in all_keywords if kw.lower() in text)

            if relevance_score > 0:
                paper['relevance_score'] = relevance_score
                relevant_papers.append(paper)

        # 按相关性排序
        relevant_papers.sort(key=lambda x: x['relevance_score'], reverse=True)

        # 去重（基于标题）
        seen_titles = set()
        unique_papers = []
        for paper in relevant_papers:
            if paper['title'] not in seen_titles:
                seen_titles.add(paper['title'])
                unique_papers.append(paper)

        return unique_papers
