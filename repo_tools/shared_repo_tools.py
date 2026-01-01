from pathlib import Path

# Repository root configuration
REPO_ROOT = Path("eshoponweb").resolve()

# Verify repository exists
if not REPO_ROOT.exists():
    print(f"⚠️  Warning: Repository not found at {REPO_ROOT}")
else:
    print(f"✅ Repository found at {REPO_ROOT}")

def list_repo_files():
    """List all files in the repository"""
    if not REPO_ROOT.exists():
        return []
    
    files = []
    for p in REPO_ROOT.rglob("*"):
        if p.is_file():
            # Skip common build/cache directories
            relative_path = str(p.relative_to(REPO_ROOT))
            if not any(skip in relative_path for skip in ["bin/", "obj/", ".git/", "node_modules/", ".vs/"]):
                files.append(relative_path)
    
    return sorted(files)

def search_in_repo(keyword: str, extensions=(".cs", ".ts", ".js", ".json", ".xml")):
    """Search for keyword in repository files"""
    if not REPO_ROOT.exists():
        return []
    
    results = []
    for p in REPO_ROOT.rglob("*"):
        if p.is_file() and p.suffix.lower() in extensions:
            # Skip build/cache directories
            relative_path = str(p.relative_to(REPO_ROOT))
            if any(skip in relative_path for skip in ["bin/", "obj/", ".git/", "node_modules/"]):
                continue
                
            try:
                content = p.read_text(encoding="utf-8", errors="ignore")
                if keyword.lower() in content.lower():
                    results.append(relative_path)
            except Exception:
                continue
    
    return sorted(results)

def read_file(path: str, max_chars: int = 50000) -> str:
    """Read file content from repository"""
    if not REPO_ROOT.exists():
        return ""
    
    file_path = REPO_ROOT / path
    if not file_path.exists():
        return f"❌ File not found: {path}"
    
    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        if len(content) > max_chars:
            content = content[:max_chars] + "\n... [truncated]"
        
        print(f"📖 Read {len(content)} chars from {path}")
        return content
    except Exception as e:
        return f"❌ Error reading {path}: {e}"

def get_repo_stats():
    """Get repository statistics"""
    if not REPO_ROOT.exists():
        return {}
    
    stats = {
        "total_files": 0,
        "file_types": {},
        "directories": set(),
        "size_bytes": 0
    }
    
    for p in REPO_ROOT.rglob("*"):
        if p.is_file():
            stats["total_files"] += 1
            ext = p.suffix.lower()
            stats["file_types"][ext] = stats["file_types"].get(ext, 0) + 1
            try:
                stats["size_bytes"] += p.stat().st_size
            except:
                pass
        elif p.is_dir():
            stats["directories"].add(str(p.relative_to(REPO_ROOT)))
    
    stats["directories"] = sorted(list(stats["directories"]))
    return stats

