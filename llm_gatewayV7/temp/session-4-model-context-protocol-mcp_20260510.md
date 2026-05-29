---
title: "Session 4 - Model Context Protocol (MCP)"
url: "https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmox61vqu000b07pguwd3pwxu/lesson"
brain: "AI"
source_type: "article"
captured_at: "2026-05-10T12:46:20.736Z"
tags: []
word_count: 2487
---
## **Session 4 - Model Context Protocol (MCP)**

## **Little Bit of Python First**

We have covered this in the last session

```
import asyncio
import time

async def say_hello():
    await asyncio.sleep(2)  # Non-blocking sleep
    print("Hello World!")

async def say_good_bye():
    await asyncio.sleep(2)  # Non-blocking sleep
    print("GoodBye World!")

async def main():
    start = time.time()

    # Run both functions concurrently
    await asyncio.gather(say_hello(), say_good_bye())

    total = time.time() - start
    print(f"Total time for this version: {total:.2f} seconds")

# Run the async program
asyncio.run(main())
```

**code.interact() & asyncio & pdb**

Soon we will be handling lots of function calls. Here is a new trend that has started and pretty useful:

```
# A simple function registry
FUNCTION_MAP = {}

def register(name: str, func):
    """Register a function manually"""
    FUNCTION_MAP[name] = func


# Define the functions without decorators
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return int(a + b)


def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    return int(a - b)


# Store functions in the registry
register("add", add)
register("subtract", subtract)


# Example usage
if __name__ == "__main__":

    # Method 1: Call functions using dictionary access
    print("Method 1: Using dictionary access")

    result1 = FUNCTION_MAP["add"](5, 3)
    print(f"5 + 3 = {result1}")

    result2 = FUNCTION_MAP["subtract"](2, 3)
    print(f"2 - 3 = {result2}")
```

**dotenv**

**dotenv** is a Python module that helps you manage secrets (environment variables) using a simple **.env** file. It allows you to store sensitive information (like API keys, database credentials, or configuration settings) separately from your code, making applications more secure and portable (especially when you add .env to your .gitifnore file).

```
# .env file
GEMINI_API_KEY=your_gemini_api_key_here
```

Example usage:

```
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Access the API key
api_key = os.getenv("GEMINI_API_KEY")

print(api_key)
```

**Python Decorators**

Decorators in Python are functions that **modify the behavior of other functions** without changing their code. They wrap a function to add extra functionality, like logging, authentication, f**ormatting input or output,** or timing execution.

```
def my_decorator(func):

    def wrapper():
        print("Before the function call")

        func()  # Call the original function

        print("After the function call")

    return wrapper


@my_decorator  # Applying the decorator
def say_hello():
    print("Hello, world!")


say_hello()
```

```
Before the function call
Hello, world!
After the function call
```

**try**

The **try** block in Python is used for **exception handling**, allowing a program to gracefully handle errors instead of crashing.

**How it works**

A **try** block **tests** a section of code for errors. If an error occurs, execution jumps to an **except** block. If there's a **finally** block, it always runs whether an error happens or not:

```
try:
    x = 10 / 0  # This will cause a ZeroDivisionError

except ZeroDivisionError:
    print("Cannot divide by zero!")

finally:
    print("This always runs.")
```

```
Cannot divide by zero!
This always runs.
```

Here's a little more complex code:

```
import asyncio


async def risky_operation(task_id: int, delay: float) -> None:
    """A function that might raise an error"""
    try:
        print(f"Task {task_id}: Starting risky operation")
        await asyncio.sleep(delay)

        # Simulate an error in task 2
        if task_id == 2:
            print(f"Task {task_id}: failed")
            raise ValueError(f"Task {task_id} failed!")

        print(f"Task {task_id}: Operation completed successfully")

    finally:
        # This will always run, even if there's an error
        print(f"Task {task_id}: Cleanup completed")


async def main():
    try:
        print("Starting main function...")

        # Create three tasks with different delays
        tasks = [
            asyncio.create_task(risky_operation(1, 2)),
            asyncio.create_task(risky_operation(2, 1)),  # This one will fail
            asyncio.create_task(risky_operation(3, 3)),
        ]

        # Wait for all tasks to complete or fail
        await asyncio.gather(*tasks, return_exceptions=True)

    finally:
        print("Main function cleanup - Always executes!")


if __name__ == "__main__":
    asyncio.run(main())
```

## **What is MCP, and why does it matter?**

**The Journey to Model Context Protocol: From Basic LLMs to an Integrated AI Ecosystem**:

1.  **Foundation LLMs: The Early Struggles:** When LLMs were first introduced, they were revolutionary in their ability to process and generate human-like text. However, they have one significant flow: they lacked true instruction-following capabilities. They could generate text based on patterns learned from vast amounts of data, but they were not inherently designed to understand or follow direct commands.  
    For example, consider asking an early foundational LLM a straight forward question:  
    **User:** "Who is the president of the USA?"  
    **LLM Response**: "The most influential person in the world."
    
    The model, instead of answering directly, generated a response based on statistical likelihood rather than clear instruction adherence.
    
    Similarly, if someone asked the model to write an email:  
    **User:** "Write an email stating that I will be on leave today."  
    **LLM Response**: "And then send it to my manager."
    
    Rather than composing an actual email, the model inferred context in an unintended way, failing to directly execute the requested task.
    
2.  **The Introduction of Supervised Fine-Tuning (SFT) and Reinforcement Learning from Human Feedback (RLHF)**
    
    To make the LLMs more useful, researchers introduced **Supervised Fine-Tuning (SFT)** and **RLHF**.
    
    1.  **SFT** involved training the model with explicit instruction-following data. Researchers curated datasets where human responses were directly associated with specific queries. This helped Models understand the structure of proper responses
        
    2.  **RLHF** further refined these responses by incorporating human preferences. AI models were fine-tuned based on which response humans rated as better, ensuring more coherent and relevant replies.
        
        This significantly improved instruction-following behavior. Now, when asked, \_"Write an email stating that I will be on leave toda\_y", the model correctly generated:
        
        **Subject**: Leave Notification  
        **Body**: Dear \[Manager's Name\], I wanted to inform you that I will be on leave today. Please let me know if you need any further details. Best regards, \[Your Name\]."
        
        However, as LLMs became more capable, new challenges arose. Users started expecting AI to handle factual and real-time queries, such as:
        
        1.  "What is the square root of 14.52321?"
            
        2.  "What is the current GDP of India?"
            
            These were difficult for the models because:
            
            1.  LLMs are **not calculators** and do not inherently perform precise mathematical operations
            2.  LLMs rely on pre-trained knowledge and **do not have real-time access to external data** **sources** like the latest economic reports or stock market updates.
3.  **The introduction of Function Calling**
    

To address these limitations, AI developers, began integrating **function-calling capabilities** into models (or their workflows). Function calling allows an AI model to invoke external tools to retrieve up-to-date information or perform specific tasks.

For instance, if someone asks:  
**User:** "What is the square root of 14.5232?"  
**LLM (with function calling)**: Calls an external math function and responds: "The square root of 14.5232 is approximately 3.81."

Similarly, if asked:  
**User**: "What is the current GDP of India?"  
**LLM (with function calling)**: Fetches real-time data or searches the internet and replies: "As of 2025, the estimated GDP of India is $3.7 trillion."

This enhancement allowed LLMs to provide **accurate, up-to-date, and computationally precise responses.** However, users quickly started demanding more **action-oriented** capabilities, such as:  
\- "Actually send this email"  
\- "Message this on Telegram"  
\- "Book a flight for me"

This pushed AI research toward an even more ambitious goal: enabling LLMs to **take actions in the real world.**

4.  **The rise of Agentic AI**

The need for action-oriented AI led to the rise of **Agentic AI**, where models could interact with various applications and APIs to execute commands on behalf of users. This meant that AI could:  
\- Access calendars to schedule meetings  
\- Send messages via Telegram, etc  
\- Perform online transactions

Initially, this was implemented **one application at a time**. AI developers built integrations for **specific** services, such as Gmail for email, Slack for messaging, and Stripe for payments. However, this approach had limitations:

**1\. Diverse Technology Stacks**: Applications are built using different programming languages and frameworks (e.g. JavaScript, Python, Go), requiring unique integration methods for each.

**2\. Inconsistent API structures**: Every application follows its own API format, request/response model, and rate limits, making it difficult to create a standardized interaction model.

**3\. Authentication Complexity**: Different services use distinct authentication mechanisms (OAuth, API keys, session-based tokens), requiring AI systems to handle multiple security protocols.

**4\. Scalability Issues**: Manually integrating with thousands of applications was impractical, leading to inefficiencies, maintenance overhead, and fragmentation in AI-assisted automation

5.  **The Birth of Model Context Protocol (MCP)**

To solve these integration challenges, a Model Context Protocol (MCP) was developed. MCP provided a unified protocol that allows AI models to interact seamlessly with any application, regardless of its underlying technology. These limitations highlighted the need for a **universal, standardized approach** - one that could seamlessly connect AI to any application without requiring individual, hand-coded integrations.

With MCP, instead of writing custom integrations for each app, developers can now define a standardized way for AI to communicate with external services. This means:

\- A single protocol can connect LLM to databases, web services, and software applications  
\- AI models can dynamically invoke tools based on context, without needing hardcoded integrations  
\- Businesses and developers can easily extend AI capabilities across various ecosystems.

**Example Use Case with MCP**

Imagine a user requests:  
**User**: "Schedule a Zoom meeting with my team tomorrow at 10 AM"

With MCP, the AI Model:  
1\. Recognizes the request.  
2\. Calls a standardized scheduling function (MCP-compliant API).  
3\. Sends a request to Zoom's API.  
4\. Retreives the meeting link and confirms: "Your Zoom meeting is scheduled for tomorrow at 10 AM. Here is the link: \[*meeting\_link*\]."

This enables a truly intelligent and autonomous AI ecosystem where models are not just passive responders but active agents capable of executing tasks across multiple domains.

The journey from basic LLMs to MCP is important to understand why MCP is important, and why we need to know it.

I am predicting that with MCP, things like lang-chain and other agentic frameworks will cease to exist, unless they integrate MCP. If they do integrate MCP, they'll survive for some time, as the next generation of LLM models will be trained on MCP workflows directly, and MCP will become more like an RAG application, where LLM refers to a "usage document" for an application and start using it.

## **How MCP Standardizes Resources, Prompts, and Tools**

First let's take a look at how an [example\_mcp\_server,](https://canvas.instructure.com/courses/12633376/files/312820623?wrap=1 "example_mcp_server.py") would look like.

We will make our client later on, but let's run this server directly using the inspector mode.

**mcp dev example\_mcp\_server.py**

\*\*![MCP-Inspector.png](https://canvas.instructure.com/courses/12633376/files/312820596/preview)  
\*\*

On this inspector, I want you to run a tool and notice the Request-Response sequence:  
![request\_response.png](https://canvas.instructure.com/courses/12633376/files/312820648/preview)

This is it! This is what MCP does internally and handles properly. It allows an LLM (actually a client, but more about it later), make a request in a fixed format. I mentioned what it wants (called a tool), which tool (name: "factorial"), and with which arguments ("a" = 12). It's now the task of the MCP server to run this and return a response (text response, and text is 479001600).

We can call any tool we want manually, but how does an LLM know which tool to call? LLM is actually already ready with "capabilities". This "capability" detail is shared, the moment any MCP connection is initiated. As you can remember in the inspector capabilities are essentially the set of:

-   Tools
-   Resources
-   Prompts
-   Ping
-   Sampling
-   Roots

When we initialize a session, we send a **list\_tools()** command. And similarly, we can seek other "capabilities as well:\]

![list\_tools-1.png](https://canvas.instructure.com/courses/12633376/files/312820664/preview)

which returns back the list like this:

![tool\_list.png](https://canvas.instructure.com/courses/12633376/files/312820806/preview)

And believe me, this complete list is then sent as part of the prompt the the LLM! (That is why we need millions of input tokens).

## **MCP Server-Client**

**Python MCP Server and Python MCP Client**

Let's build a very simple [MCP Server](https://canvas.instructure.com/courses/12633376/files/312821227?wrap=1 "mcp_server.py"), and [MCP Client](https://canvas.instructure.com/courses/12633376/files/312821241?wrap=1 "mcp_client.py") and run it. A few things that you should know:

-   our clients or servers can be in Python, typescript, java, kotlin, or even C#
-   our client can "run" the MCP server, we do not need to manually start the server

**Python MCP Server and TypeScript MCP Client**

Now let's use the same [MCP Server](https://canvas.instructure.com/courses/12633376/files/312821293?wrap=1 "mcp_server-1.py") and connect it to a [TypeScript MCP Client](https://canvas.instructure.com/courses/12633376/files/312821330?wrap=1 "mcp_client.ts") ([package.json](https://canvas.instructure.com/courses/12633376/files/312821351?wrap=1 "package.json"), [tsconfig.json](https://canvas.instructure.com/courses/12633376/files/312821361?wrap=1 "tsconfig.json")).

Takeaway? Server and clients can be in any of the above-specified languages.

**Python MCP Server, TypeScript MCP Client, and React Frontend**

Now let's take it little forward and [make a frontend](https://canvas.instructure.com/courses/12633376/files/312821400?wrap=1 "react_frontend_python_serverClient.zip"). Go inside this folder and run "npm install" followed by "npm run dev" (only if you have node installed and you know what these commands are, else wait for future sessions).

## **Agentic Use**

Make a simple [Agentic use MCP](https://canvas.instructure.com/courses/12633376/files/312821471?wrap=1 "AgenticMCPUse.py"). Simply run this file (make sure that you have a .env file with GEMINI\_API\_KEY=gbhfd78wegf97243gr4fd84rfg79324f924 ) (of course, this is a fake key) and notice the output!

![agentic\_output.png](https://canvas.instructure.com/courses/12633376/files/312821473/preview)

This is the first time you have shared your Server's capabilities with available tools (tools\_description). There's a lot of code that I had to write to format the text being sent, but let's talk about that later on.

And finally, another (incomplete) [example](https://canvas.instructure.com/courses/12633376/files/312821483?wrap=1 "talk2mcp-2.py") using this [server](https://canvas.instructure.com/courses/12633376/files/312821495?wrap=1 "example2-3.py").

## **Assignment**

So the example above is incomplete, as I was manually calling the paint application, then drawing on it and then writing. Paint App doesn't have an MCP server, so that is what we'll need to do. I called 3 commands: open\_paint, draw\_rectangle, and then add\_text\_in\_paint. Your assignment is to call it using Agent.

-   You need to play with the prompt to make sure LLM can call it
-   You cannot manually call any paint-related commands
-   You'll need to change a few options in the server, as I have 2 monitors, and I was issuing commands for my second monitor. You may also need to change pixel locations.
-   You'll also need to pip install win32gui, win32con, win32api,and pywinauto. If you're on Linux or Mac, then find similar commands using ChatGPT.
-   You can use Paint, PowerPoint, KeyNote, Libre, or anything you want. Basically, draw a rectangle and then write inside the final result.

What are you doing?

-   Learning that [prompting](https://github.com/jujumilk3/leaked-system-prompts/blob/main/cursor-ide-agent-claude-sonnet-3.7_20250309.md) really is the key here! Do not worry about the input token limit, Gemini Flash 2.0 can handle 1 million of them
-   That promoting is not the ONLY key! How you process inputs and outputs is also super important.
-   You are asking a question and making the agent write that inside a box in the paint application.
-   Also hacking an application that doesn't have an API (that the MCP Server can access) to connect it to an MCP Client. This basically means you can make an LLM run a CNC machine (more on this later when we start processing UI/Display Images).

Submission:

1.  YouTube video clearly showing the paint (or another app) with added text, and then scrolling through the LLM logs, where I can see that you indeed made LLM do it
2.  Link to your talk2mcp.py file on GitHub, where I can see how you did it
3.  \[BONUS OPTIONAL 2000 Points\]: Another video, where instead of drawing, you receive an email ([Gmail](https://medium.com/@jason.summer/create-a-gmail-agent-with-model-context-protocol-mcp-061059c07777)) from this LLM using Gmail MCP. Show LLM logs as well.

[FULL CLASS CODE](https://canvas.instructure.com/courses/12633376/files/313628147?wrap=1 "class_code.zip")

## **Video**

Studio

GMeet