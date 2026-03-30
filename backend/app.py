from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

GITHUB_TOKEN = os.getenv('GITHUB_TOKEN', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

def get_repo_info(owner, repo):
    headers = {'Accept': 'application/vnd.github.v3+json'}
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'
    
    repo_url = f'https://api.github.com/repos/{owner}/{repo}'
    repo_response = requests.get(repo_url, headers=headers)
    
    if repo_response.status_code != 200:
        return None, repo_response.status_code
    
    repo_data = repo_response.json()
    
    commits_url = f'https://api.github.com/repos/{owner}/{repo}/commits?per_page=100'
    commits_response = requests.get(commits_url, headers=headers)
    commits = commits_response.json() if commits_response.status_code == 200 else []
    
    languages_url = f'https://api.github.com/repos/{owner}/{repo}/languages'
    languages_response = requests.get(languages_url, headers=headers)
    languages = languages_response.json() if languages_response.status_code == 200 else {}
    
    contributors_url = f'https://api.github.com/repos/{owner}/{repo}/contributors?per_page=10'
    contributors_response = requests.get(contributors_url, headers=headers)
    contributors = contributors_response.json() if contributors_response.status_code == 200 else []
    
    return {
        'name': repo_data.get('name'),
        'full_name': repo_data.get('full_name'),
        'description': repo_data.get('description'),
        'stars': repo_data.get('stargazers_count', 0),
        'forks': repo_data.get('forks_count', 0),
        'watchers': repo_data.get('watchers_count', 0),
        'open_issues': repo_data.get('open_issues_count', 0),
        'license': repo_data.get('license', {}).get('name', 'No license'),
        'language': repo_data.get('language'),
        'topics': repo_data.get('topics', []),
        'default_branch': repo_data.get('default_branch'),
        'created_at': repo_data.get('created_at'),
        'updated_at': repo_data.get('updated_at'),
        'pushed_at': repo_data.get('pushed_at'),
        'size': repo_data.get('size', 0),
        'commits_count': len(commits),
        'contributors_count': len(contributors),
        'languages': languages
    }, 200

def analyze_repo(repo_info):
    score = 0
    factors = []
    
    stars = repo_info.get('stars', 0)
    if stars > 1000:
        score += 30
        factors.append(f"Impressive! {stars} stars - highly popular project")
    elif stars > 100:
        score += 20
        factors.append(f"Good star count: {stars} stars")
    elif stars > 10:
        score += 10
        factors.append(f"{stars} stars - getting some traction")
    else:
        factors.append(f"Only {stars} stars - needs more visibility")
    
    forks = repo_info.get('forks', 0)
    if forks > 500:
        score += 20
        factors.append(f"High fork count: {forks} - community actively building on it")
    elif forks > 50:
        score += 15
        factors.append(f"Good community interest: {forks} forks")
    elif forks > 10:
        score += 10
        factors.append(f"{forks} forks - some community engagement")
    
    commits = repo_info.get('commits_count', 0)
    if commits > 500:
        score += 20
        factors.append(f"Very active! {commits} commits shows dedication")
    elif commits > 100:
        score += 15
        factors.append(f"Good activity: {commits} commits")
    elif commits > 20:
        score += 10
        factors.append(f"{commits} commits - some ongoing work")
    
    contributors = repo_info.get('contributors_count', 0)
    if contributors > 20:
        score += 15
        factors.append(f"Strong community: {contributors} contributors")
    elif contributors > 5:
        score += 10
        factors.append(f"{contributors} contributors - collaborative project")
    
    languages = repo_info.get('languages', {})
    if languages:
        main_lang = max(languages, key=languages.get)
        score += 5
        factors.append(f"Main language: {main_lang}")
    
    if repo_info.get('license') != 'No license':
        score += 5
        factors.append(f"Properly licensed ({repo_info.get('license')})")
    
    if repo_info.get('topics'):
        score += 5
        factors.append(f" Well-documented with {len(repo_info.get('topics', []))} topics")
    
    size = repo_info.get('size', 0)
    if size > 10000:
        factors.append(f"Large codebase: {size}KB")
    elif size > 1000:
        factors.append(f"Medium-sized: {size}KB")
    
    score = min(score, 100)
    
    rating = "S-Tier (Elite)" if score >= 90 else \
             "A-Tier (Excellent)" if score >= 75 else \
             "B-Tier (Good)" if score >= 60 else \
             "C-Tier (Average)" if score >= 40 else \
             "D-Tier (Needs Work)" if score >= 20 else \
             "F-Tier (Get to Work)"
    
    return {
        'score': score,
        'rating': rating,
        'factors': factors,
        'repo_info': repo_info
    }

def generate_roast(repo_info, analysis):
    stars = repo_info.get('stars', 0)
    forks = repo_info.get('forks', 0)
    commits = repo_info.get('commits_count', 0)
    contributors = repo_info.get('contributors_count', 0)
    rating = analysis['rating']
    score = analysis['score']
    
    roasts = []
    
    if score < 40:
        roasts.append("This repo is giving 'my first hello world' energy 😬")
    if stars < 10:
        roasts.append(f"Only {stars} stars? Your mom probably starred it twice.")
    if forks < 5:
        roasts.append(f"{forks} forks... even your cat could fork better code.")
    if commits < 20:
        roasts.append(f"Showing up to the commit history with just {commits} commits? Oof.")
    if contributors < 3:
        roasts.append("Solo developer or abandoned project? Can't tell the difference.")
    if stars > 1000 and score > 80:
        roasts.append("Okay, I'll admit it - this repo is actually impressive. Respect! 👏")
    
    roasts.append(f"Final verdict: {rating} (Score: {score}/100)")
    
    return " | ".join(roasts) if roasts else "An interesting choice..."

@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    repo_url = data.get('repo_url', '').strip()
    
    if not repo_url:
        return jsonify({'error': 'Please provide a GitHub repository URL'}), 400
    
    repo_url = repo_url.replace('https://github.com/', '').replace('http://github.com/', '')
    repo_url = repo_url.rstrip('/')
    
    parts = repo_url.split('/')
    if len(parts) < 2:
        return jsonify({'error': 'Invalid GitHub repository URL. Use format: owner/repo'}), 400
    
    owner, repo = parts[0], parts[1].replace('.git', '')
    
    repo_info, status = get_repo_info(owner, repo)
    
    if status == 404:
        return jsonify({'error': 'Repository not found. Check the URL and try again.'}), 404
    elif status == 403:
        return jsonify({'error': 'Rate limited. Please try again later or provide a GitHub token.'}), 403
    elif status != 200:
        return jsonify({'error': f'Error fetching repository (status: {status})'}), status
    
    analysis = analyze_repo(repo_info)
    roast = generate_roast(repo_info, analysis)
    
    return jsonify({
        'repo_info': repo_info,
        'analysis': analysis,
        'roast': roast
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'error': 'Please provide a message'}), 400
    
    if not OPENAI_API_KEY:
        return jsonify({
            'response': 'Chat API not configured. Please provide OPENAI_API_KEY in .env file.',
            'uses_fallback': True
        })
    
    try:
        headers = {
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'openai/gpt-3.5-turbo',
            'messages': [
                {'role': 'system', 'content': 'You are a witty, humorous developer assistant that roasts people based on their GitHub repos. Be funny but not mean. Keep responses concise.'},
                {'role': 'user', 'content': message}
            ],
            'max_tokens': 300
        }
        
        response = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            json=payload
        )
        
        if response.status_code != 200:
            return jsonify({
                'response': f'API error: {response.status_code} - {response.text}',
                'uses_fallback': True
            })
        
        result = response.json()
        return jsonify({
            'response': result['choices'][0]['message']['content'],
            'uses_fallback': False
        })
    except Exception as e:
        return jsonify({
            'response': f'Chat error: {str(e)}. Try analyzing a repo instead!',
            'uses_fallback': True
        })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
