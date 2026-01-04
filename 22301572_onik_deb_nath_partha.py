#task1
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

sky_rgb = [0.0, 0.0, 0.0]  
transition_to_light = False  
transition_to_dark = False  
is_rain_active = False  
water_drops = []  
wind_angle = 0  


screen_w = 1000
screen_h = 600


def iterate():
    glViewport(0, 0, screen_w, screen_h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, screen_w, 0.0, screen_h, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def draw_window():
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    # Left window structure
    glVertex2f(400, 240)  
    glVertex2f(450, 240)
    glVertex2f(450, 280)
    glVertex2f(450, 280)
    glVertex2f(400, 280)
    glVertex2f(400, 240)    
    # Right window structure
    glVertex2f(550, 240)  
    glVertex2f(600, 240)
    glVertex2f(600, 280)
    glVertex2f(600, 280)
    glVertex2f(550, 280)
    glVertex2f(550, 240) 
    glEnd()


def draw_door():
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    glVertex2f(470, 200)  
    glVertex2f(530, 200)
    glVertex2f(530, 280)
    glVertex2f(530, 280)
    glVertex2f(470, 280) 
    glVertex2f(470, 200)   
    glEnd() 


def draw_square():
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    glVertex2f(350, 200)  
    glVertex2f(650, 200)
    glVertex2f(650, 300)
    glVertex2f(650, 300)
    glVertex2f(350, 300)
    glVertex2f(350, 200)     
    glEnd()  


def draw_triangle():
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    glVertex2f(300, 300)  
    glVertex2f(700, 300)  
    glVertex2f(500, 400)  
    glEnd()

def update_raindrops():
    global water_drops, wind_angle
    for raindrop in water_drops:
        raindrop[0] += wind_angle * raindrop[2] * 0.5
        raindrop[1] -= raindrop[2]  
        
        if raindrop[1] < -raindrop[3] or raindrop[0] < -20 or raindrop[0] > screen_w + 20:
            raindrop[1] = screen_h + raindrop[3]  
            raindrop[0] = random.uniform(0, screen_w)


def draw_raindrops():
    global water_drops
    glColor3f(0.0, 0.0, 1.0)  
    glLineWidth(1)  
    glBegin(GL_LINES)
    tilt_amount = 0.5
    for raindrop in water_drops:
        start_x, start_y, _, drop_len = raindrop
        if wind_angle == -1:  
            finish_x = start_x - tilt_amount * drop_len
            finish_y = start_y - drop_len
        elif wind_angle == 1:  
            finish_x = start_x + tilt_amount * drop_len
            finish_y = start_y - drop_len
        else:  
            finish_x = start_x
            finish_y = start_y - drop_len
        glVertex2f(start_x, start_y)  
        glVertex2f(finish_x, finish_y) 
    glEnd()


def raindrops():
    global water_drops
    water_drops = []
    for _ in range(300):  
        pos_x = random.uniform(0, screen_w)  
        pos_y = random.uniform(0, screen_h)   
        fall_velocity = random.uniform(5, 15) 
        drop_length = random.uniform(10, 50)  
        water_drops.append([pos_x, pos_y, fall_velocity, drop_length])


def draw_hills(start_x, start_y):
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    for _ in range(10):   
        glColor3f(0.0, 1.0, 0.0)
        glVertex2f(start_x, 350) 
        glColor3f(0.0, 1.0, 0.0) 
        glVertex2f(start_y, 350) 
        glColor3f(1.0, 1.0, 1.0) 
        glVertex2f((start_x + start_y) // 2, 450)
        start_x += 100
        start_y += 100  
    glEnd()


def draw_land():
    glPointSize(5)
    glBegin(GL_TRIANGLES)
    glVertex2f(0, 0)  
    glVertex2f(screen_w, 0)  
    glVertex2f(screen_w, 375) 
    glVertex2f(screen_w, 375) 
    glVertex2f(0, 375)
    glVertex2f(0, 0)  
    glEnd() 


def mouse(button, state, x, y):
    global wind_angle, is_rain_active
    if is_rain_active and state == GLUT_DOWN:
        if button == GLUT_LEFT_BUTTON:
            wind_angle = -1 
        elif button == GLUT_RIGHT_BUTTON:
            wind_angle = 1   
    glutPostRedisplay()


def keyPressed(key, x, y):
    global transition_to_light, transition_to_dark, is_rain_active
    if key == b'n':
        transition_to_light = True   
        
    elif key == b'm':
        transition_to_dark = True 
        
    elif key == b'r':  
        is_rain_active = not is_rain_active
        wind_angle = 0
        if is_rain_active:
            raindrops()
    glutPostRedisplay()

def showScreen():
    global sky_rgb, transition_to_light, transition_to_dark
    
   
    if transition_to_light:
        sky_rgb[0] = min(sky_rgb[0] + 0.001, 1.0)  
        sky_rgb[1] = min(sky_rgb[1] + 0.001, 1.0)  
        sky_rgb[2] = min(sky_rgb[2] + 0.001, 1.0)  
        
        if sky_rgb[0] >= 1.0 and sky_rgb[1] >= 1.0 and sky_rgb[2] >= 1.0:
            transition_to_light = False
        
    
    elif transition_to_dark:
        sky_rgb[0] = max(sky_rgb[0] - 0.001, 0.0)  
        sky_rgb[1] = max(sky_rgb[1] - 0.001, 0.0)  
        sky_rgb[2] = max(sky_rgb[2] - 0.001, 0.0)  
        
        if sky_rgb[0] <= 0.0 and sky_rgb[1] <= 0.0 and sky_rgb[2] <= 0.0:
            transition_to_dark = False
    
   
    glClearColor(*sky_rgb, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    
    
    glColor3f(0.647, 0.365, 0.265)
    draw_land()
    
    
    draw_hills(0, 100)
    
    
    glColor3f(0.0, 0.0, 1.0)
    draw_triangle()
    
    
    glColor3f(1.0, 1.0, 1.0)
    draw_square()
    
    
    glColor3f(0.0, 0.0, 1.0)
    draw_door()
    
    
    glColor3f(0.50, 0.50, 1.0)
    draw_window()
    
    
    if is_rain_active:
        update_raindrops()
    if is_rain_active:
        draw_raindrops()
    
    
    if transition_to_light or transition_to_dark or is_rain_active:
        glutPostRedisplay()
    
    glutSwapBuffers()


glutInit()
glutInitDisplayMode(GLUT_RGBA)
glutInitWindowSize(screen_w, screen_h) 
glutInitWindowPosition(0, 0)
window_id = glutCreateWindow(b"CSE423 Assignment - Rainfall Scene") 
glutKeyboardFunc(keyPressed)
glutMouseFunc(mouse)
glutDisplayFunc(showScreen)

glutMainLoop()

#task2

# from OpenGL.GL import *
# from OpenGL.GLUT import *
# from OpenGL.GLU import *
# import random
# import time


# WINDOW_W = 1000
# WINDOW_H = 600

# moving_points = []
# speed_multiplier = 1
# is_paused = False
# blink_active = False
# prev_blink_time = 0
# blink_duration = 0.5


# def handle_special_keys(k, mx, my):
#     global speed_multiplier
#     speed_change = 0.1
#     if k == GLUT_KEY_UP:
#         speed_multiplier += speed_change
#     elif k == GLUT_KEY_DOWN:
#         speed_multiplier = max(speed_change, speed_multiplier - speed_change)

# def handle_keyboard(k, mx, my):
#     global is_paused
#     if k == b'\x1b':
#         glutLeaveMainLoop()
#     elif k == b' ':
#         is_paused = not is_paused

# def handle_mouse(btn, st, mx, my):
#     global moving_points, blink_active
#     if st != GLUT_DOWN:
#         return
    
#     if btn == GLUT_LEFT_BUTTON:
#         blink_active = not blink_active
#     elif btn == GLUT_RIGHT_BUTTON:
#         pos_x = mx
#         pos_y = WINDOW_H - my
#         vel_x, vel_y = random.choice([(-1, 1), (-1, -1), (1, 1), (1, -1)])
#         rgb = (random.random(), random.random(), random.random())
#         moving_points.append([pos_x, pos_y, vel_x, vel_y, rgb, True])


# def render_points():
#     global moving_points
#     for pt in moving_points:
#         px, py, vx, vy, clr, show = pt
#         if (not blink_active) or (blink_active and show):
#             glColor3f(*clr)
#             glBegin(GL_POINTS)
#             glVertex2f(px, py)
#             glEnd()

# def display():
#     glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
#     glLoadIdentity()
#     move_points()
#     toggle_blink()
#     render_points()
#     glutSwapBuffers()


# def toggle_blink():
#     global moving_points, prev_blink_time, blink_active
#     if not blink_active:
#         return
    
#     curr_time = time.time()
#     if curr_time - prev_blink_time >= blink_duration:
#         for pt in moving_points:
#             pt[5] = not pt[5]
#         prev_blink_time = curr_time

# def move_points():
#     global moving_points
#     if not is_paused:
#         for pt in moving_points:
#             px, py, vx, vy, clr, show = pt
#             px += vx * speed_multiplier
#             py += vy * speed_multiplier
            
#             if px <= 0 or px >= WINDOW_W:
#                 vx *= -1
#             if py <= 0 or py >= WINDOW_H:
#                 vy *= -1
            
#             pt[0], pt[1], pt[2], pt[3] = px, py, vx, vy

# def timer_callback(val):
#     glutPostRedisplay()
#     glutTimerFunc(16, timer_callback, 0)


# def setup_projection():
    
#     glViewport(0, 0, WINDOW_W, WINDOW_H)
#     glMatrixMode(GL_PROJECTION)
#     glLoadIdentity()
#     glOrtho(0.0, WINDOW_W, 0.0, WINDOW_H, -1.0, 1.0)
#     glMatrixMode(GL_MODELVIEW)
#     glLoadIdentity()


# glutInit()
# glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
# glutInitWindowSize(WINDOW_W, WINDOW_H)
# glutInitWindowPosition(0, 0)
# glutCreateWindow(b"Interactive_Points_Animation")
# glPointSize(10)

# setup_projection()

# glutDisplayFunc(display)
# glutMouseFunc(handle_mouse)
# glutKeyboardFunc(handle_keyboard)
# glutSpecialFunc(handle_special_keys)
# glutTimerFunc(0, timer_callback, 0)

# glutMainLoop()