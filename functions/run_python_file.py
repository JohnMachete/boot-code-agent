import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file, if it exists.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read the content from, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Argument list item"
                ),
                description="List of arguments to provide the python script.",
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
    
        command = ["python", target_file]
        if args:
            command.extend(args)
            
        process = subprocess.run(command, capture_output=True, text=True, timeout=30)
    
        # If the process exited with a non-zero returncode, include "Process exited with code X".
        if process.returncode != 0:
            return f"Process exited with code {process.returncode}"
        
        # If no output was produced in stdout or stderr (both of which are attributes of CompletedProcess), add "No output produced".
        if not process.stdout and not process.stderr:
            return f"No output produced"
        
        # Otherwise, include any text in stdout prefixed with STDOUT:, and any text in stderr prefixed with STDERR:.
        return f"STDOUT:{process.stdout}\nSTDERR:{process.stderr}"


    except Exception as e:
        return f"Error: executing Python file: {e}"