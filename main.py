import argparse
import os
from dotenv import load_dotenv

from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt


load_dotenv(".env")
api_key = os.environ.get("GEMINI_API_KEY")

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

client = genai.Client(api_key=api_key)

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

for _ in range(20):
    # call the model, handle responses, etc.
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt))

    if not response.usage_metadata:
        raise Exception("No metadata returned from LLM request")

    if not response.candidates:
        raise Exception("No candidates received")
    
    for candidate in response.candidates:
        messages.append(candidate.content)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    function_responses = []
    if not response.function_calls:
        print(f"Response:\n{response.text}")
        if _ == 20:
            exit(1)
        break
    else:
        for function_call in response.function_calls:
            # print(f"Calling function: {function_call.name}({function_call.args})")
            function_response = call_function(function_call)
            if not function_response.parts or not function_response.parts[0].function_response:
                raise Exception(f"{function_call.name}({function_call.args}) did not return parts\n{function_response}")
            
            function_responses.append(function_response.parts[0])
            if args.verbose:
                print(f"-> {function_response.parts[0].function_response.response}")
        
        messages.append(types.Content(role="user", parts=function_responses))
