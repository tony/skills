---
max_turns: 8
timeout_seconds: 240
allowed_tools: [Read, Glob, Grep, Skill]
---
/lean:lean-writing Tighten this paragraph for our docs. Reader: a developer integrating the API for the first time.

"It is important to note that the client will basically retry requests up to 3 times, and it uses a backoff which is exponential with a base of 2 and starts at 0.5. This is because the gateway sheds load. However, it doesn't do that for POST unless you pass a key. The reason for this is that it could end up creating it twice. When it gives up it raises the last one, not a RetryError, so if you were catching that in the 1.x version you will need to go ahead and change it. The total should be kept under the 10 second limit that the gateway has."
