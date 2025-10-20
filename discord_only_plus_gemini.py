from dotenv import load_dotenv
from google import genai
import discord
import os

# Load environment variables from .env file
load_dotenv()

gemini_client = genai.Client()

# System prompt placeholder - replace with your desired system prompt
SYSTEM_PROMPT = """You are a lab technician assistant to help engineers in a device lab.
You should provide accurate and relevant responses to guide them to fix device control problems.
Make sure you limit your response to 1800 characters in length."""

# Set up intents
intents = discord.Intents.default()
intents.message_content = True  # Ensure that your bot can read message content

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print('We have logged in as {0.user}'.format(client))

async def get_gemini_response(prompt: str) -> str:
    """
    Get a response from the Gemini API.
    
    Args:
        prompt (str): The user's message/prompt
        
    Returns:
        str: The generated response from Gemini
    """
    try:
        # Generate content with system instruction
        response = gemini_client.models.generate_content(
            model="models/gemini-2.5-flash",
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT),
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Sorry, I encountered an error: {str(e)}"

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$support'):
        # Extract the actual message/prompt (remove the $support prefix)
        user_message = message.content[8:].strip()
        
        if not user_message:
            await message.channel.send('Please provide a message after $support')
            return
            
        # Send a typing indicator while processing
        async with message.channel.typing():
            # Get response from Gemini
            response = await get_gemini_response(user_message)

            # Send the response back to Discord
            await message.channel.send(response)

client.run(os.getenv('TOKEN'))