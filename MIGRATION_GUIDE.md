# A2A Migration Guide

This guide helps you decide when and how to migrate from direct function calls to A2A messaging.

## When to Use Each Approach

### Use Direct Calls When:
- ✅ **Single machine deployment** - All agents run on same machine
- ✅ **Simple workflows** - Linear agent-to-agent flow
- ✅ **Small scale** - Processing small to medium repositories
- ✅ **Development/Testing** - Rapid prototyping and debugging
- ✅ **Synchronous processing** - No need for concurrent agent execution

### Use A2A Messaging When:
- 🔄 **Distributed deployment** - Agents run on different machines
- 🔄 **Complex workflows** - Multiple agents need to collaborate
- 🔄 **Large scale** - Processing multiple repositories concurrently
- 🔄 **Production systems** - Need reliability, monitoring, and error handling
- 🔄 **Async processing** - Agents can work independently and concurrently

## Migration Phases

### Phase 1: Current State (Recommended for now)
```python
# Keep using direct calls
from agents.coordinator import run
result = run()
```

**Benefits:**
- Simple and working
- Easy to debug
- Low overhead
- No breaking changes

### Phase 2: Hybrid Approach (When scaling needs arise)
```python
# Use hybrid coordinator
from agents.hybrid_coordinator import run_direct, run_a2a
import asyncio

# Direct mode (default)
result = run_direct()

# A2A mode (when needed)
result = asyncio.run(run_a2a())
```

**Benefits:**
- Gradual migration
- Choose mode per use case
- Backward compatibility

### Phase 3: Full A2A (For production scale)
```python
# Full A2A messaging
from a2a import MessageFactory, message_router
import asyncio

async def generate_requirements():
    msg = MessageFactory.create_generation_request("client")
    response = await message_router.route_message(msg)
    return response

result = asyncio.run(generate_requirements())
```

**Benefits:**
- Full scalability
- Message auditing
- Error recovery
- Distributed processing

## Decision Matrix

| Requirement | Direct Calls | A2A Messaging |
|-------------|--------------|---------------|
| Single repository | ✅ Recommended | ⚠️ Overkill |
| Multiple repositories | ⚠️ Sequential only | ✅ Concurrent |
| Local deployment | ✅ Perfect fit | ⚠️ Unnecessary |
| Distributed deployment | ❌ Not possible | ✅ Required |
| Simple debugging | ✅ Easy | ⚠️ More complex |
| Production monitoring | ⚠️ Limited | ✅ Comprehensive |
| Error recovery | ⚠️ Basic | ✅ Advanced |
| Message auditing | ❌ None | ✅ Full tracking |

## Performance Comparison

### Direct Calls
- **Latency:** ~10-50ms per agent call
- **Memory:** Low overhead
- **CPU:** Minimal messaging overhead
- **Scalability:** Single machine only

### A2A Messaging
- **Latency:** ~50-200ms per message (includes validation, routing)
- **Memory:** Higher overhead (message objects, queues)
- **CPU:** Message processing overhead
- **Scalability:** Horizontal scaling possible

## Recommended Migration Path

### For Your Current System:
1. **Keep direct calls** - Your system works well as-is
2. **Add A2A gradually** - Only when you need specific features
3. **Use hybrid coordinator** - Best of both worlds

### Triggers for Migration:
- Need to process multiple repositories simultaneously
- Want to deploy agents on different machines
- Need comprehensive error handling and retry logic
- Require message auditing for compliance
- System becomes too complex for direct calls

### Example Migration Scenarios:

#### Scenario 1: Processing Multiple Repositories
```python
# Before (sequential)
for repo in repositories:
    result = process_repository(repo)
    results.append(result)

# After (concurrent with A2A)
async def process_all_repositories(repositories):
    tasks = []
    for repo in repositories:
        msg = MessageFactory.create_generation_request("batch_processor", repo_path=repo)
        task = message_router.route_message(msg)
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    return results
```

#### Scenario 2: Adding Remote Agents
```python
# Before (local only)
result = analyze_repo(message)

# After (can be remote)
msg = MessageFactory.create_analyze_repository_request("client")
response = await message_router.route_message(msg)  # Can route to remote agent
```

## Testing Both Approaches

### Test Direct Calls
```bash
python3 agents/coordinator.py
```

### Test A2A Messaging
```bash
COORDINATOR_MODE=a2a python3 agents/hybrid_coordinator.py
```

### Test A2A Framework
```bash
python3 a2a/example_usage.py
```

## Conclusion

**For your current needs: Stick with direct calls.**

The A2A framework is there when you need it, but don't feel pressured to migrate immediately. Your current approach is:
- ✅ Working well
- ✅ Simple to maintain
- ✅ Appropriate for current scale
- ✅ Easy to debug and extend

Consider A2A when you have specific scalability, distribution, or monitoring requirements that direct calls can't handle.