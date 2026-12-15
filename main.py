import flet as ft
from flet import ElevatedButton, FilePicker, FilePickerResultEvent, Page, Row, Text, icons
from datetime import datetime
import pytz
from flet import CrossAxisAlignment

selected_content = None
# correct_password = "senha"

class Message():
    def __init__(self, user_name: str, text: str, message_type: str):
        self.user_name = user_name
        self.text = text
        self.message_type = message_type

class ChatMessage(ft.Row):
    def __init__(self, message: Message, is_sent_by_user: bool):
        super().__init__()
        self.cross_alignment = CrossAxisAlignment.START

        avatar_color = self.get_avatar_color(message.user_name)

        avatar = ft.CircleAvatar(
            content=ft.Text(self.get_initials(message.user_name)),
            color=ft.colors.BLACK,
            bgcolor=avatar_color,
        )

        time_label = ft.Text(datetime.now(pytz.timezone('America/Sao_Paulo')).strftime("%H:%M"), color=ft.colors.OUTLINE, size=10)

        message_column = ft.Column(
            [
                ft.Text(message.user_name, weight="bold", color=avatar_color),
                ft.Text(message.text, selectable=True, color=ft.colors.OUTLINE),
                time_label,
            ],
            tight=True,
            spacing=5,
        )

        if is_sent_by_user:
            self.controls = [avatar, message_column]
        else:
            self.controls = [message_column, avatar]


    def get_initials(self, user_name: str):
        return user_name[:1].capitalize() if user_name else "Unknown"

    def get_avatar_color(self, user_name: str):
        colors_lookup = [
            ft.colors.AMBER, ft.colors.BLUE, ft.colors.CYAN, ft.colors.GREEN, ft.colors.INDIGO, ft.colors.LIME,
            ft.colors.ORANGE, ft.colors.PINK, ft.colors.PURPLE, ft.colors.RED, ft.colors.TEAL, ft.colors.YELLOW,
        ]
        return colors_lookup[hash(user_name) % len(colors_lookup)]

def main(page: ft.Page):

    page.title = "Flet Chat"

    # Variável de controle para o estado do ícone
    is_dark_mode = False

    # Função para enviar o conteúdo selecionado (arquivo ou texto) no chat
    def send_content_in_chat(e):
        if selected_content:
            page.pubsub.send_all(Message(page.session.get("user_name"), selected_content, message_type="chat_message"))
        else:
            # Se nenhum conteúdo estiver selecionado, envie uma mensagem de texto vazia
            send_message_click(None)

    def lamp_icon_click(e):
        nonlocal is_dark_mode

        # Alterna entre os ícones
        if is_dark_mode:
            page.bgcolor = "#222426"
            icon = ft.icons.LIGHTBULB
        else:
            page.bgcolor = ft.colors.WHITE
            icon = ft.icons.LIGHTBULB_OUTLINED

        # Atualiza o ícone e inverte o estado
        lamp_icon.icon = icon
        is_dark_mode = not is_dark_mode

        # Atualiza a cor do texto da barra de mensagem
        new_message.bgcolor = ft.colors.GREY if is_dark_mode else "#4F5359"

        page.update()

    lamp_icon = ft.IconButton(
        icon=ft.icons.LIGHTBULB_OUTLINED,
        on_click=lamp_icon_click,
        tooltip="Modo Claro/Escuro",
    )

    # Pick files dialog
    def pick_files_result(e: FilePickerResultEvent):
        global selected_content
        if e.files:
            selected_content = f"Arquivo: {e.files[0].name}"
            selected_files.value = selected_content
            selected_files.color = ft.colors.OUTLINE
        else:
            selected_content = None
            selected_files.value = "Cancelado!"
            selected_files.color = ft.colors.OUTLINE  # Define a cor da mensagem "Cancelado!"
        selected_files.update()

    pick_files_dialog = FilePicker(on_result=pick_files_result)
    selected_files = Text()

    # Save file dialog
    def save_file_result(e: FilePickerResultEvent):
        if e.path:
            save_file_path.value = e.path
            save_file_path.color = ft.colors.OUTLINE
        else:
            save_file_path.value = "Cancelado!"
            save_file_path.color = ft.colors.OUTLINE
        save_file_path.update()

    save_file_dialog = FilePicker(on_result=save_file_result)
    save_file_path = Text()

    # Open directory dialog
    def get_directory_result(e: FilePickerResultEvent):
        if e.path:
            directory_path.value = e.path
            directory_path.color = ft.colors.OUTLINE
        else:
            directory_path.value = "Cancelado!"
            directory_path.color = ft.colors.OUTLINE
        directory_path.update()

    get_directory_dialog = FilePicker(on_result=get_directory_result)
    directory_path = Text()

    # hide all dialogs in overlay
    page.overlay.extend([pick_files_dialog, save_file_dialog, get_directory_dialog])

    page.add(
        ft.Row(
            [
                lamp_icon,  # Adiciona o ícone da lâmpada no início
                ft.IconButton(
                    icon=icons.UPLOAD_FILE,
                    on_click=lambda _: pick_files_dialog.pick_files(allow_multiple=True),
                    tooltip="Enviar Arquivo",
                ),
                selected_files,

                ft.IconButton(
                    icon=icons.SAVE,
                    on_click=lambda _: save_file_dialog.save_file(),
                    tooltip="Salvar Arquivo",
                ),

                save_file_path,
                ft.IconButton(
                    tooltip="Abrir diretório",
                    icon=icons.FOLDER_OPEN,
                    on_click=lambda _: get_directory_dialog.get_directory_path(),
                ),
                directory_path,
            ]
        )
    )
    def join_chat_click(e):
        if not join_user_name.value:
            join_user_name.error_text = "O nome não pode ficar em branco!"
            join_user_name.update()
        # elif join_password.value != correct_password:
        #     join_password.error_text = "Senha incorreta!"
        #     join_password.update()
        else:
            page.session.set("user_name", join_user_name.value)
            page.dialog.open = False
            new_message.prefix = ft.Text(f"{join_user_name.value}: ")
            page.pubsub.send_all(Message(user_name=join_user_name.value, text=f"{join_user_name.value} entrou na conversa!!.", message_type="login_message"))
            page.update()

    def send_message_click(e):
        global selected_content
        if new_message.value != "":
            selected_content = new_message.value
            page.pubsub.send_all(Message(page.session.get("user_name"), selected_content, message_type="chat_message"))
            new_message.value = ""
            new_message.focus()
            page.update()

    def on_message(message: Message):
        if message.message_type == "chat_message":
            is_sent_by_user = message.user_name == page.session.get("user_name")
            alignment = "start" if is_sent_by_user else "end"

            m = ChatMessage(message, is_sent_by_user)
            m.horizontal_alignment = alignment

        elif message.message_type == "login_message":
            m = ft.Text(message.text, italic=True, color=ft.colors.OUTLINE, size=12)

        chat.controls.append(m)
        page.update()

    page.pubsub.subscribe(on_message)

    join_user_name = ft.TextField(
        label="Insira seu nome para entrar:",
        autofocus=True,
        on_submit=join_chat_click,
    )
    # join_password = ft.TextField(
    #     label="Inserir a senha:",
    #     password=True,
    #     on_submit=join_chat_click,
    # )
    page.dialog = ft.AlertDialog(
        open=True,
        modal=True,
        title=ft.Text("Bem Vindo!"),
        # content=ft.Column([join_user_name, join_password], width=300, height=120, tight=True),
        content=ft.Column([join_user_name], width=300, height=120, tight=True),
        actions=[ft.ElevatedButton(text="Entrar no bate-papo", on_click=join_chat_click)],
        actions_alignment="end",
    )

    chat = ft.ListView(
        expand=True,
        spacing=10,
        auto_scroll=True,
    )

    new_message = ft.TextField(
        hint_text="Escreva sua mensagem",
        autofocus=True,
        shift_enter=True,
        min_lines=1,
        max_lines=5,
        filled=True,
        expand=True,
        on_submit=send_message_click,
    )

    page.add(
        ft.Container(
            content=chat,
            border=ft.border.all(1, ft.colors.OUTLINE),
            border_radius=5,
            padding=10,
            expand=True,
        ),
        ft.Row(
            [
                new_message,
                ft.IconButton(
                    icon=ft.icons.SEND_ROUNDED,
                    tooltip="Enviar mensagem",
                    on_click=send_content_in_chat,
                ),
            ]
        ),
    )

ft.app(port=8550, target=main, view=ft.WEB_BROWSER)