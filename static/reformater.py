def reformater():
    print('running reformater')
    new_file = ""
    with open("swagger-ui.css", "r", encoding="utf-8") as file:
        for line in file.readlines():
            for char in line:
                if char == "}":
                    new_file += "\n" + char + "\n"
                elif char == "{":
                    new_file += " " + char + "\n\t"
                elif char == ";":
                    new_file += char + "\n\t"
                else:
                    new_file += char

    with open("swagger-ui.css", "w", encoding="utf-8") as file:
        file.writelines(new_file)
    print('reformatted')


def color_inverter():
    print('running color inverter')

    def normalize_hex(hex_color: str) -> str:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join([c * 2 for c in hex_color])
        return hex_color

    def lighten_dark_hex(hex_color: str) -> str:
        hex_color = normalize_hex(hex_color)
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            luminance = 0.299 * r + 0.587 * g + 0.114 * b
            if luminance < 100:
                return "#FFFFFF"
            else:
                return f"#{hex_color.upper()}"
        except Exception as e:
            print(f"Error processing color {hex_color}: {e}")
            return f"#{hex_color.upper()}"

    def main():
        color_texts = []
        with open("swagger-ui.css", "r", encoding="utf-8") as file:
            color_bool = False
            temp_text = ''
            for line in file.readlines():
                for char in line:
                    if char == "#":
                        color_bool = True
                        temp_text += char
                    elif color_bool:
                        if char in [";", "}", "\n", " ", "!"]:
                            color_bool = False
                            color_texts.append(temp_text)
                            temp_text = ''
                        else:
                            temp_text += char

        combo = set()
        for i, color in enumerate(color_texts, start=1):
            print(f'----------- {i} -----------')
            print(color)
            new_color = lighten_dark_hex(color)
            combo.add((color, new_color))
            print(new_color)
        print(f'Total colors processed: {len(combo)}')
        return combo

    print('finished color inverter')
    return main()


def color_swapper(combos):
    new_file = ""
    with open("swagger-ui.css", "r", encoding="utf-8") as file:
        new_file = file.read()

    for original, replacement in combos:
        new_file = new_file.replace(original, replacement)

    with open("swagger-ui.css", "w", encoding="utf-8") as file:
        file.writelines(new_file)
    print('colors swapped')


# Run the functions
combos = color_inverter()
color_swapper(combos)
reformater()
