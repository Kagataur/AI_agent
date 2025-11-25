import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite a file. Content to be changed is find in the user's prompt under simple quote",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The file path to write or overwrite a file, relative to the working directory, content is under simple quote",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative filepath leading to the file to overwrite. Creat the file if it doesn't exist"
            ),
            "content":types.Schema(
                type=types.Type.STRING,
                description="Content to save into the file target"
            ),

        },
    ),
)

def write_file(working_directory, file_path, content):
    try: 
        relat_target_file = os.path.join(working_directory, file_path)
        abs_target_file = os.path.abspath(relat_target_file)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_target_file.startswith(abs_working_dir):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(abs_target_file):
            with open(abs_target_file, "x") as file:
                file_content = file.write(content)
        else:        
            with open(abs_target_file, "w") as file:
                file_content = file.write(content)

        if file_content:
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        
    except Exception as error:
        return f"Error: {error}"
        