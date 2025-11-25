import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Working directory, it is not allowed to do anaything with one of its parents' directories",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:

        relative_target_dir = os.path.join(working_directory, directory)
        abs_target_dir = os.path.abspath(relative_target_dir)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_target_dir.startswith(abs_working_dir):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if os.path.isdir(abs_target_dir)==False:
            return f'Error: "{directory}" is not a directory'
        
        whole_dir_description=""
        for element in os.listdir(abs_target_dir):
            element_path = os.path.join(abs_target_dir, element)
            size =  os.path.getsize(element_path)
            is_dir = os.path.isdir(element_path)
            dir_description = f" - {element}: file_size={size} bytes, is_dir={is_dir}\n"
            whole_dir_description += dir_description

        return whole_dir_description
    
    except Exception as error:
        return f"Error: {error}"