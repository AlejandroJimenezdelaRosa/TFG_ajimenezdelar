import pygame
from ui.menu_inicio import MenuInicio
from ui.video_player import VideoPlayer
from ui.capitulo1 import Capitulo1
from ui.capitulo2 import Capitulo2
from ui.ui_manager import UIManager
from ui.escena_combate import EscenaCombate
from ui.minijuego_cervezas import MinijuegoCervezas

pygame.init()
pygame.mixer.init()
window = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()

# Escenas
menu = MenuInicio(window)
video = VideoPlayer("game/ui/assets/videos/intro.mp4", (1280, 720),"game/ui/assets/videos/intro.mp3")
capitulo1 = Capitulo1()
capitulo2 = None

combate = None
minijuego = None
ui = None

estado = "menu"
fade_alpha = 0
fade_surface = pygame.Surface((1280, 720))
fade_surface.fill((0, 0, 0))

resultado_final = None  # para guardar victoria/derrota

espera_intro = 0
alpha_video = 0

fade_video = pygame.Surface((1280, 720))
fade_video.fill((0, 0, 0))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ============================================================
        # BLOQUEO TOTAL DE EVENTOS SI ESTAMOS EN EL MENÚ DE AYUDA
        # ============================================================
        if estado == "combate" and combate and combate.estado == "ayuda":

            # Cerrar menú haciendo clic en el icono
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if combate.rect_icono_ayuda.collidepoint(event.pos):
                    combate.estado = "seleccion"
                    continue

            # Scroll del menú
            if event.type == pygame.MOUSEWHEEL:
                combate.ayuda_scroll += event.y * 30
                continue

            continue

        # ============================================================
        # MANEJO NORMAL DE EVENTOS
        # ============================================================

        if estado == "menu":
            opcion = menu.handle_event(event)
            if opcion == "Nueva Partida":
                estado = "transicion_video"
                fade_alpha = 0

                espera_intro = 0
                alpha_fin_video = 0

                video = VideoPlayer(
                    "game/ui/assets/videos/intro.mp4",(1280, 720), "game/ui/assets/videos/intro.mp3")
                
        elif estado == "capitulo1":
            if ui:
                ui.handle_event(event)

        elif estado == "capitulo2":
            if ui:
                ui.handle_event(event)

        elif estado == "final":
            if ui:
                ui.handle_event(event)

        elif estado == "combate":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if combate.rect_icono_ayuda.collidepoint(event.pos):
                    combate.estado = "ayuda"
                    continue

        elif estado == "minijuego_cervezas":
            pass

    # ================================
    # DIBUJO Y UPDATE DE ESCENAS
    # ===============================
    
    if estado == "menu":
        menu.draw()

    elif estado == "transicion_video":
        menu.draw()
        fade_alpha += 5
        fade_surface.set_alpha(fade_alpha)
        window.blit(fade_surface, (0, 0))
        if fade_alpha >= 255:
            estado = "video_intro"

    elif estado == "video_intro":
        video.draw(window)
        if video.finished:
            # Fundido progresivo a negro
            if alpha_video < 255:
                alpha_video += 3
            fade_video.set_alpha(alpha_video)
            window.blit(fade_video, (0, 0))

            # Esperar 3 segundos cuando la pantalla ya esté negra
            if alpha_video >= 255:
                espera_intro += clock.get_time()
                if espera_intro >= 3000:
                    ui = UIManager(window, capitulo1.partida)
                    capitulo1.partida.ui = ui
                    capitulo1.on_enter()
                    estado = "capitulo1"

    elif estado == "video_derrota":
        video_derrota.draw(window)
        if video_derrota.finished:
            if combate and combate.partida.capitulo == 1:
                capitulo1.reiniciar_tras_derrota()
                ui = UIManager(window,capitulo1.partida)
                capitulo1.partida.ui = ui
                capitulo1.mostrar_dialogo_derrota()
                combate = None
                estado = "capitulo1"

            elif combate and combate.partida.capitulo == 2:
                capitulo2.reiniciar_tras_derrota()
                ui = UIManager(window,capitulo2.partida)
                capitulo2.partida.ui = ui
                capitulo2.mostrar_dialogo_derrota()
                combate = None
                estado = "capitulo2"

    # ====================
    # CAPÍTULO 1
    # ====================
    elif estado == "capitulo1":
        keys = pygame.key.get_pressed()
        siguiente_estado = capitulo1.update(window, keys)

        if ui:
            ui.draw()

        if siguiente_estado == "combate":
            capitulo1.posicion_pre_combate = (
                capitulo1.jugador.x,
                capitulo1.jugador.y
            )

            combate = EscenaCombate(capitulo1.partida,"game/ui/assets/videos/vs_intro.mp4","game/ui/assets/videos/vs_intro_audio.mp3")
            estado = "combate"

        elif siguiente_estado == "capitulo2":
            capitulo2 = Capitulo2()
            capitulo2.partida = capitulo1.partida 
            ui = UIManager(window, capitulo2.partida)
            capitulo2.partida.ui = ui
            capitulo2.on_enter()
            estado = "capitulo2"

    # ====================================
    # CAPÍTULO 2
    # ====================================
    elif estado == "capitulo2":
        keys = pygame.key.get_pressed()
        siguiente_estado = capitulo2.update(window, keys)

        if ui:
            ui.draw()

        # Combate
        if siguiente_estado == "combate":
            combate = EscenaCombate(capitulo2.partida,"game/ui/assets/videos/vs_gallito.mp4","game/ui/assets/videos/vs_gallito_audio.mp3")
            estado = "combate"

        # Minijuego de cervezas si se añade
        elif siguiente_estado == "minijuego_cervezas":
            minijuego = MinijuegoCervezas(capitulo2.partida)
            estado = "minijuego_cervezas"

        # final bonito
        elif siguiente_estado == "final":
            capitulo2.partida.narrar("NARRADOR: Abandonas la Peña del Gallo Rojo y emprendes el camino de vuelta a casa.")
            capitulo2.partida.narrar("NARRADOR: Las palabras de Gallito siguen resonando en tu cabeza.")
            capitulo2.partida.narrar("NARRADOR: Durante estas dos noches has comprobado que el problema no está en beber más que los demás.")
            capitulo2.partida.narrar("NARRADOR: El verdadero reto consiste en saber cuándo parar.")
            capitulo2.partida.narrar("NARRADOR: Cada decisión tiene consecuencias.")
            capitulo2.partida.narrar("NARRADOR: Y conocer tus límites puede marcar la diferencia.")
            capitulo2.partida.narrar("NARRADOR: Gracias por jugar.")
            estado = "final"

    # =====================================
    # MINIJUEGO CERVEZAS (Si se añade)
    # ======================================
    elif estado == "minijuego_cervezas":
        keys = pygame.key.get_pressed()
        resultado = minijuego.update(window, keys)

        if resultado == "fin_minijuego":
            if minijuego.resultado == "exito":
                capitulo2.partida.narrar("GALLITO: Bueno… no está mal. Tienes buen pulso.")
                capitulo2.partida.narrar("GALLITO: Vale, ahora sí podemos hablar.")
            else:
                capitulo2.partida.narrar("GALLITO: ¡Jajaja! Te has pasado. Vuelve cuando aprendas a llenar una jarra.")

            estado = "capitulo2"

    # ================
    # PANTALLA FINAL
    # ===============
    elif estado == "final":
        window.fill((0, 0, 0))
        if ui:
            ui.draw()
        dialogo = capitulo2.partida.ui.dialogue

        if not dialogo.visible and len(dialogo.queue) == 0:
            fuente = pygame.font.SysFont("Arial", 42)
            texto1 = fuente.render("FIN DEL PROTOTIPO", True, (255, 255, 255))
            texto2 = fuente.render("Gracias por jugar", True, (255, 255, 255))
            window.blit(texto1, texto1.get_rect(center=(640, 300)))
            window.blit(texto2, texto2.get_rect(center=(640, 380)))
            
    # =================
    # COMBATE
    # =================
    elif estado == "combate":
        keys = pygame.key.get_pressed()
        resultado = combate.update(window, keys)

        if resultado == "victoria":
            resultado_final = resultado
            estado = "transicion_fin_combate"
            fade_alpha = 0
            fade_surface.set_alpha(0)
            continue

        elif resultado == "derrota":
            video_derrota = VideoPlayer("game/ui/assets/videos/derrota.mp4",(1280, 720),"game/ui/assets/videos/derrota.mp3")
            estado = "video_derrota"
            continue

    # ===========================================
    # TRANSICIÓN NEGRA AL SALIR DEL COMBATE
    # ===========================================
    elif estado == "transicion_fin_combate":
        combate.draw(window)

        fade_alpha += 10
        if fade_alpha > 255:
            fade_alpha = 255

        fade_surface.set_alpha(fade_alpha)
        window.blit(fade_surface, (0, 0))

        # Cuando está completamente negro se vuelve al capítulo correcto
        if fade_alpha >= 255:

            # Si el combate pertenece al capítulo 1
            if combate.partida.capitulo == 1:
                capitulo1 = Capitulo1()
                capitulo1.partida = combate.partida

                ui = UIManager(window, capitulo1.partida)
                capitulo1.partida.ui = ui

                capitulo1.on_fin_combate(resultado_final)
                estado = "capitulo1"

            # Si el combate pertenece al capítulo 2
            elif combate.partida.capitulo == 2:
                capitulo2 = Capitulo2()
                capitulo2.partida = combate.partida

                ui = UIManager(window, capitulo2.partida)
                capitulo2.partida.ui = ui

                capitulo2.on_fin_combate(resultado_final)
                estado = "capitulo2"

    pygame.display.update()
    clock.tick(60)
