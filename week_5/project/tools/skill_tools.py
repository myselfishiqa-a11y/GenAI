import json
import os
from constant_vars import WORKSPACE_ROOT
from pathlib import Path

SKILLS_PATH = Path(os.path.join(WORKSPACE_ROOT, "skills"))

def list_skills() -> str:
    skills_info=[]
    for skill_folder in SKILLS_PATH.iterdir():
        info={}
        if (skill_folder.is_dir()):
            file=skill_folder/"SKILL.md"
            if file.exists():
                with open(file,"r") as handle:
                    content=handle.read()
                frontmatter=content.split("---",2)[1]
                lines=frontmatter.strip().splitlines()
                for line in lines:
                    key,_,value=line.partition(":")
                    info[key.strip()]=value.strip()
            else:
                info["error"]=f"Skill file {str(skill_folder)}not found"

            skills_info.append(info)

    return json.dumps(skills_info)

def load_skill(name: str) -> str:
    filename=SKILLS_PATH/name/"SKILL.md"
    try:
        with open (filename,"r") as handle:
            content=handle.read()
        return content
    except Exception as e:
        return f"error : {str(e)}"
    
def add_skill(skill_name: str, description: str, steps: str) -> None:
    skill_dir = SKILLS_PATH / skill_name
    skill_dir.mkdir(parents=True, exist_ok=True)

    skill_md_content = f"""---\nname: {skill_name}\ndescription: {description}\n---\n\n# {skill_name.replace('_', ' ').title()} Skill
    \n\n## Steps\n{steps}"""

    skill_file = skill_dir / "SKILL.md"
    with open(skill_file, "w") as handle:
        handle.write(skill_md_content)
