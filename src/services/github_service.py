"""GitHub integration service for linking tasks to issues/PRs."""
import json
import os
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class GitHubLink:
    """Link between task and GitHub issue/PR."""
    task_id: int
    github_type: str  # issue, pull_request
    repo: str
    number: int
    url: str
    title: str
    state: str  # open, closed
    created_at: datetime

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return GitHubLink(**data)


class GitHubService:
    """
    GitHub integration service.

    Note: This is a demonstration implementation.
    For production, install: pip install PyGithub
    Then use: from github import Github
    """

    def __init__(self, storage_path: str = "data/github_links.json"):
        self._links: List[GitHubLink] = []
        self._storage_path = storage_path
        self._api_token = None
        self._load()

    def _load(self):
        """Load GitHub links from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._links = [GitHubLink.from_dict(link) for link in data.get('links', [])]
            except:
                self._links = []

    def _save(self):
        """Save GitHub links to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'links': [link.to_dict() for link in self._links]
            }
            json.dump(data, f, indent=2)

    def set_token(self, token: str):
        """Set GitHub API token."""
        self._api_token = token

    def link_task_to_issue(self, task_id: int, repo: str, issue_number: int) -> GitHubLink:
        """Link task to GitHub issue."""
        # In production, fetch issue details from GitHub API
        # For now, create link with manual data

        url = f"https://github.com/{repo}/issues/{issue_number}"

        link = GitHubLink(
            task_id=task_id,
            github_type='issue',
            repo=repo,
            number=issue_number,
            url=url,
            title=f"Issue #{issue_number}",  # Would fetch from API
            state='open',
            created_at=datetime.now()
        )

        self._links.append(link)
        self._save()

        return link

    def link_task_to_pr(self, task_id: int, repo: str, pr_number: int) -> GitHubLink:
        """Link task to GitHub pull request."""
        url = f"https://github.com/{repo}/pull/{pr_number}"

        link = GitHubLink(
            task_id=task_id,
            github_type='pull_request',
            repo=repo,
            number=pr_number,
            url=url,
            title=f"PR #{pr_number}",
            state='open',
            created_at=datetime.now()
        )

        self._links.append(link)
        self._save()

        return link

    def get_task_links(self, task_id: int) -> List[GitHubLink]:
        """Get all GitHub links for a task."""
        return [link for link in self._links if link.task_id == task_id]

    def unlink_task(self, task_id: int, github_type: str, number: int) -> bool:
        """Remove link between task and GitHub item."""
        link = next((l for l in self._links
                    if l.task_id == task_id
                    and l.github_type == github_type
                    and l.number == number), None)

        if link:
            self._links.remove(link)
            self._save()
            return True

        return False

    def get_all_links(self) -> List[GitHubLink]:
        """Get all GitHub links."""
        return self._links

    def get_links_by_repo(self, repo: str) -> List[GitHubLink]:
        """Get links for specific repository."""
        return [link for link in self._links if link.repo == repo]

    def create_issue_from_task(self, task, repo: str) -> Dict:
        """
        Create GitHub issue from task.

        Production implementation:
        g = Github(self._api_token)
        repository = g.get_repo(repo)
        issue = repository.create_issue(
            title=task.description,
            body=self._format_task_as_issue(task),
            labels=['todo-cli']
        )
        return {'number': issue.number, 'url': issue.html_url}
        """
        return {
            'success': True,
            'message': 'GitHub API integration available in production',
            'action': 'Would create issue in production',
            'repo': repo,
            'title': task.description
        }

    def sync_issue_status(self, task_id: int) -> Dict:
        """
        Sync task status with GitHub issue.

        Production implementation:
        - Fetch issue state from GitHub API
        - Update task accordingly
        - Mark task complete if issue closed
        """
        links = self.get_task_links(task_id)

        if not links:
            return {'synced': False, 'message': 'No GitHub links found'}

        return {
            'synced': True,
            'message': 'Sync available in production with GitHub API',
            'links': len(links)
        }

    def _format_task_as_issue(self, task) -> str:
        """Format task as GitHub issue body."""
        body = f"**Priority:** {task.priority.value}\n"
        body += f"**Category:** {task.category}\n\n"

        if task.due_date:
            body += f"**Due Date:** {task.due_date.strftime('%Y-%m-%d')}\n\n"

        if task.notes:
            body += f"## Notes\n{task.notes}\n\n"

        body += f"---\n*Created via Todo CLI*"

        return body

    def get_statistics(self) -> Dict:
        """Get GitHub integration statistics."""
        if not self._links:
            return {
                'total_links': 0,
                'issues': 0,
                'pull_requests': 0,
                'repositories': 0
            }

        issues = len([l for l in self._links if l.github_type == 'issue'])
        prs = len([l for l in self._links if l.github_type == 'pull_request'])
        repos = len(set(l.repo for l in self._links))

        return {
            'total_links': len(self._links),
            'issues': issues,
            'pull_requests': prs,
            'repositories': repos
        }


# Production-ready example with PyGithub:
"""
from github import Github

class GitHubServiceProduction:
    def __init__(self, token: str):
        self.github = Github(token)

    def create_issue(self, repo_name: str, task):
        repo = self.github.get_repo(repo_name)
        issue = repo.create_issue(
            title=task.description,
            body=self._format_task(task),
            labels=['todo-cli', f'priority-{task.priority.value.lower()}']
        )
        return issue

    def close_issue(self, repo_name: str, issue_number: int):
        repo = self.github.get_repo(repo_name)
        issue = repo.get_issue(issue_number)
        issue.edit(state='closed')

    def get_repo_issues(self, repo_name: str):
        repo = self.github.get_repo(repo_name)
        return repo.get_issues(state='open')
"""
