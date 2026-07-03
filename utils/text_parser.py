import re
import utils.units as units

def extract_title_and_text(input_text):
    """
    Extracts the recipe title from the first line, unless it is a section header.
    Returns a tuple: (title, text_without_title)
    """
    lines = [l.strip() for l in input_text.split("\n") if l.strip()]
    if not lines:
        return "Untitled", ""

    first_line = lines[0]

    if re.match(r"(?i)ingredients|steps|instructions|directions", first_line):
        title = "Untitled"
        text_without_title = "\n".join(lines)
    else:
        title = first_line
        text_without_title = "\n".join(lines[1:])

    return title, text_without_title

def split_sections(text):
    text_ingredients = ""
    text_steps = ""

    ingredients_match = re.split(r"(?i)ingredients\s*:", text)
    if len(ingredients_match) > 1:
        recipe_text = ingredients_match[1]

        steps_match = re.split(r"(?i)(instructions|steps|directions)\s*:", recipe_text)
        text_ingredients = steps_match[0]
        if len(steps_match) > 1:
            text_steps = steps_match[-1] 

    return text_ingredients.strip(), text_steps.strip()

def split_ingredients(text):
    """
    Split the ingredients section into individual ingredient lines.
    Handles bullets, semicolons, and commas before numbers.
    """
    text = text.replace("\r", "\n")
    text = re.sub(r";", "\n", text)
    text = re.sub(r"^[▢•\-*]\s*", "", text, flags=re.MULTILINE)

    lines = text.split("\n")

    ingredients = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        parts = re.split(r",\s*(?=\d)", line) 
        for part in parts: 
            cleaned = part.strip() 
            if cleaned: 
                ingredients.append(cleaned)
    
    return ingredients

def parse_ingredient(text):
    """
    Parse an ingredient line into quantity, unit, and item.
    Uses units.py to validate possible units.
    """
    match = re.match(r"^(\d+(?:[./]\d+)?)\s*(\w+)?\s+(.*)", text)

    if match:
        quantity = match.group(1)
        possible_unit = match.group(2)
        rest = match.group(3)

        if possible_unit in units.UNITS:
            unit = possible_unit
            item = rest
        else:
            unit = ""
            if rest:
                item = f"{possible_unit} {rest}" if possible_unit else rest
            else:
                item = possible_unit if possible_unit else ""
    else:
        quantity = ""
        unit = ""
        item = text
    
    return {"quantity": quantity, "unit": unit, "item": item.strip()}

def parse_steps(text):
    """
    Split steps into separate steps, handling:
    - Numbered steps: 1., 2., ...
    - Step X: labels
    - Bullet points: • - * ▢
    - Multi-line bullets
    """
    text = text.replace("\r", "")  
    lines = text.split("\n")
    steps = []
    current_step = ""

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if re.match(r"^(?:\d+\.\s+|Step\s+\d+:|[▢•\-*]\s+)", line):
            if current_step:
                steps.append(current_step.strip())
            current_step = re.sub(r"^(?:\d+\.\s+|Step\s+\d+:|[▢•\-*]\s+)", "", line).strip()
        else:
            if current_step:
                current_step += " " + line
            else:
                current_step = line

    if current_step:
        steps.append(current_step.strip())

    return steps

def recombine_elements(recipe):
    full_text = recipe['title'] + "\n\nIngredients:\n"

    for ing in recipe['ingredients']:
        line = " ".join(filter(None, [ing["quantity"], ing["unit"], ing["item"]]))
        full_text += line + "\n"

    full_text += "\nSteps:\n"
    for i, step in enumerate(recipe['steps'], 1):
        full_text += f"{i}. {step}\n"

    return full_text