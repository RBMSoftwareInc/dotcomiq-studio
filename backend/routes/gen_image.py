import sys
from PIL import Image, ImageDraw, ImageFont

# Define category-specific styles (background color, icon)
CATEGORY_STYLES = {
    "Mens": {
        "background_color": (30, 30, 50),  # Dark blue-gray for a sleek fashion look
        "icon": "shirt",  # We'll draw a shirt icon
        "text_color": (255, 255, 255, 255),  # White text
    },
    "Womens": {
        "background_color": (50, 30, 50),  # Dark purple for elegance
        "icon": "dress",  # We'll draw a dress icon
        "text_color": (255, 255, 255, 255),
    },
    "Electronics": {
        "background_color": (20, 40, 40),  # Dark teal for a techy feel
        "icon": "circuit",  # We'll draw a circuit icon
        "text_color": (255, 255, 255, 255),
    },
    "Home": {
        "background_color": (40, 40, 20),  # Dark olive for a cozy feel
        "icon": "house",  # We'll draw a house icon
        "text_color": (255, 255, 255, 255),
    },
    "Books": {
        "background_color": (50, 40, 30),  # Dark brown for a classic look
        "icon": "book",  # We'll draw a book icon
        "text_color": (255, 255, 255, 255),
    },
    "default": {
        "background_color": (40, 40, 40),  # Dark gray as fallback
        "icon": "generic",  # Generic icon
        "text_color": (255, 255, 255, 255),
    },
}


def draw_icon(draw, icon_type: str, width: int, height: int):
    """
    Draws a category-specific icon on the image.

    Args:
        draw: ImageDraw object to draw on.
        icon_type (str): Type of icon to draw (e.g., 'shirt', 'circuit').
        width (int): Width of the image.
        height (int): Height of the image.
    """
    icon_size = min(width, height) // 4
    icon_x = (width - icon_size) // 2
    icon_y = (height - icon_size) // 2

    if icon_type == "shirt":  # Men's fashion
        shirt_height = icon_size * 2
        draw.rectangle(
            [icon_x, icon_y, icon_x + icon_size, icon_y + shirt_height],
            fill=(100, 100, 150),  # Light blue-gray
            outline=(255, 255, 255),
            width=2
        )
        collar_width = icon_size // 3
        draw.polygon(
            [
                (icon_x + (icon_size - collar_width) // 2, icon_y),
                (icon_x + (icon_size + collar_width) // 2, icon_y),
                (icon_x + icon_size // 2, icon_y + collar_width)
            ],
            fill=(150, 150, 200)
        )
    elif icon_type == "dress":  # Women's fashion
        dress_height = icon_size * 2
        draw.polygon(
            [
                (icon_x + icon_size // 2, icon_y),
                (icon_x, icon_y + dress_height),
                (icon_x + icon_size, icon_y + dress_height)
            ],
            fill=(150, 100, 150),  # Light purple
            outline=(255, 255, 255),
            width=2
        )
    elif icon_type == "circuit":  # Electronics
        draw.rectangle(
            [icon_x, icon_y, icon_x + icon_size, icon_y + icon_size],
            fill=(0, 100, 100),  # Teal
            outline=(255, 255, 255),
            width=2
        )
        draw.line(
            [icon_x + icon_size // 4, icon_y, icon_x + icon_size // 4, icon_y + icon_size],
            fill=(255, 255, 0),
            width=2
        )
    elif icon_type == "house":  # Home
        draw.rectangle(
            [icon_x, icon_y + icon_size // 2, icon_x + icon_size, icon_y + icon_size],
            fill=(100, 100, 50),  # Olive
            outline=(255, 255, 255),
            width=2
        )
        draw.polygon(
            [
                (icon_x, icon_y + icon_size // 2),
                (icon_x + icon_size, icon_y + icon_size // 2),
                (icon_x + icon_size // 2, icon_y)
            ],
            fill=(150, 150, 100)
        )
    elif icon_type == "book":  # Books
        draw.rectangle(
            [icon_x, icon_y, icon_x + icon_size, icon_y + icon_size],
            fill=(100, 80, 50),  # Brown
            outline=(255, 255, 255),
            width=2
        )
        draw.line(
            [icon_x + icon_size // 6, icon_y, icon_x + icon_size // 6, icon_y + icon_size],
            fill=(255, 255, 255),
            width=2
        )
    else:  # Generic
        draw.rectangle(
            [icon_x, icon_y, icon_x + icon_size, icon_y + icon_size],
            fill=(80, 80, 80),
            outline=(255, 255, 255),
            width=2
        )


def generate_contextual_image(width: int, height: int, title: str, description: str, category: str, output_path: str):
    """
    Generates a contextually relevant image based on the category, with title and description.

    Args:
        width (int): Width of the image in pixels.
        height (int): Height of the image in pixels.
        title (str): Title to overlay on the image.
        description (str): Description to overlay on the image.
        category (str): Category of the asset (e.g., 'Mens', 'Electronics').
        output_path (str): Path to save the resulting image.
    """
    try:
        # Step 1: Select the style based on the category
        style = CATEGORY_STYLES.get(category, CATEGORY_STYLES["default"])

        # Step 2: Create the base image with the background color
        image = Image.new("RGB", (width, height), color=style["background_color"]).convert("RGBA")
        draw = ImageDraw.Draw(image)

        # Step 3: Draw the category-specific icon
        draw_icon(draw, style["icon"], width, height)

        # Step 4: Create a semi-transparent overlay for text readability
        overlay = Image.new("RGBA", image.size, (0, 0, 0, 128))
        image = Image.alpha_composite(image, overlay)

        # Step 5: Prepare to draw text on the image
        draw = ImageDraw.Draw(image)

        # Step 6: Load a font (scale font size based on image width)
        font_size = max(16, width // 20)  # Dynamic font size
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()

        # Step 7: Define text positions and colors
        title_position = (20, 20)
        description_position = (20, 60)
        text_color = style["text_color"]

        # Step 8: Draw the title and description
        draw.text(title_position, title, fill=text_color, font=font)
        draw.text(description_position, description, fill=text_color, font=font)

        # Step 9: Convert back to RGB and save
        final_image = image.convert("RGB")
        final_image.save(output_path, "JPEG")
        print(f"Image saved successfully at {output_path}")

    except Exception as e:
        print(f"Error generating image: {str(e)}")
        sys.exit(1)


# Command-line interface
if __name__ == "__main__":
    if len(sys.argv) != 7:
        print(
            "Usage: python generate_contextual_image.py <width> <height> <title> <description> <category> <output_path>")
        sys.exit(1)

    try:
        width = int(sys.argv[1])
        height = int(sys.argv[2])
        title = sys.argv[3]
        description = sys.argv[4]
        category = sys.argv[5]
        output_path = sys.argv[6]

        generate_contextual_image(width, height, title, description, category, output_path)
    except ValueError as e:
        print(f"Error: Width and height must be integers. {str(e)}")
        sys.exit(1)