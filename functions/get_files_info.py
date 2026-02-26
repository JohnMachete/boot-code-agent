import os

from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself).",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'    
        
        target_dir_list_raw = os.listdir(target_dir)
        dir_string = "current" if directory == "." else "'" + directory + "'"
        target_dir_list = [f"Result for {dir_string} directory:"]
        for dir_item in target_dir_list_raw:
            full_dir_item = os.path.normpath(os.path.join(target_dir, dir_item))
            target_dir_list.append(f"  - {dir_item}: file_size={os.path.getsize(full_dir_item)} bytes, is_dir={os.path.isdir(full_dir_item)}")
        
        return "\n".join(target_dir_list)
    except Exception as ex:
        return f"Error: {ex}"
    