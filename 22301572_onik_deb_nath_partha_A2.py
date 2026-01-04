from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import time


WIDTH = 800
HEIGHT = 600


points = 0
is_running = True
is_over = False
auto_mode = False


basket_w = 100
basket_h = 20
basket_pos_x = (WIDTH - basket_w) // 2
basket_pos_y = 50
basket_rgb = (1.0, 1.0, 1.0)
basket_velocity = 300


diamond_radius = 10
diamond_pos_x = random.randint(100, WIDTH - 100)
diamond_pos_y = HEIGHT - 50
fall_velocity = 120.0
fall_accel = 5.0
diamond_rgb = (
    random.uniform(0.7, 1.0),
    random.uniform(0.7, 1.0),
    random.uniform(0.7, 1.0)
)

prev_time = time.time()

def determine_zone(x1, y1, x2, y2):
    delta_x = x2 - x1
    delta_y = y2 - y1
    
    if abs(delta_x) > abs(delta_y):
        if delta_x >= 0 and delta_y >= 0:
            return 0
        elif delta_x < 0 and delta_y >= 0:
            return 3
        elif delta_x < 0 and delta_y < 0:
            return 4
        else:
            return 7
    else:
        if delta_x >= 0 and delta_y >= 0:
            return 1
        elif delta_x < 0 and delta_y >= 0:
            return 2
        elif delta_x < 0 and delta_y < 0:
            return 5
        else:
            return 6

def convert_to_zone0(zone, x, y):
    conversions = {
        0: (x, y),
        1: (y, x),
        2: (y, -x),
        3: (-x, y),
        4: (-x, -y),
        5: (-y, -x),
        6: (-y, x),
        7: (x, -y)
    }
    return conversions[zone]

def convert_from_zone0(zone, x, y):
    conversions = {
        0: (x, y),
        1: (y, x),
        2: (-y, x),
        3: (-x, y),
        4: (-x, -y),
        5: (-y, -x),
        6: (y, -x),
        7: (x, -y)
    }
    return conversions[zone]

def midpoint_line_zone0(zone, x1, y1, x2, y2):
    delta_x = x2 - x1
    delta_y = y2 - y1
    decision = 2 * delta_y - delta_x
    increment_e = 2 * delta_y
    increment_ne = 2 * (delta_y - delta_x)
    
    current_x = x1
    current_y = y1
    
    while current_x <= x2:
        final_x, final_y = convert_from_zone0(zone, current_x, current_y)
        glVertex2f(final_x, final_y)
        
        if decision > 0:
            decision += increment_ne
            current_y += 1
        else:
            decision += increment_e
        
        current_x += 1

def render_line(x1, y1, x2, y2):
    z = determine_zone(x1, y1, x2, y2)
    x1_z0, y1_z0 = convert_to_zone0(z, x1, y1)
    x2_z0, y2_z0 = convert_to_zone0(z, x2, y2)
    midpoint_line_zone0(z, x1_z0, y1_z0, x2_z0, y2_z0)

def render_gem():
    glColor3f(*diamond_rgb)
    glPointSize(2)
    glBegin(GL_POINTS)
    
    render_line(diamond_pos_x, diamond_pos_y + diamond_radius, 
                diamond_pos_x + diamond_radius, diamond_pos_y)
    render_line(diamond_pos_x + diamond_radius, diamond_pos_y, 
                diamond_pos_x, diamond_pos_y - diamond_radius)
    render_line(diamond_pos_x, diamond_pos_y - diamond_radius, 
                diamond_pos_x - diamond_radius, diamond_pos_y)
    render_line(diamond_pos_x - diamond_radius, diamond_pos_y, 
                diamond_pos_x, diamond_pos_y + diamond_radius)
    
    glEnd()

def render_basket():
    glColor3f(*basket_rgb)
    glPointSize(2)
    glBegin(GL_POINTS)
    
    render_line(basket_pos_x + 15, basket_pos_y, 
                basket_pos_x, basket_pos_y + basket_h)
    render_line(basket_pos_x, basket_pos_y + basket_h, 
                basket_pos_x + basket_w, basket_pos_y + basket_h)
    render_line(basket_pos_x + basket_w, basket_pos_y + basket_h, 
                basket_pos_x + basket_w - 15, basket_pos_y)
    render_line(basket_pos_x + basket_w - 15, basket_pos_y, 
                basket_pos_x + 15, basket_pos_y)
    
    glEnd()

def render_controls():
    glPointSize(2)
    glBegin(GL_POINTS)
    
    
    glColor3f(0.0, 0.8, 0.8) 
    render_line(40, HEIGHT - 30, 20, HEIGHT - 40)
    render_line(20, HEIGHT - 40, 40, HEIGHT - 50)
    render_line(20, HEIGHT - 40, 60, HEIGHT - 40)
    
   
    glColor3f(1.0, 0.75, 0.0)
    
    if is_running:
        
        render_line(WIDTH//2 - 10, HEIGHT - 45, WIDTH//2 - 10, HEIGHT - 35)
        render_line(WIDTH//2 + 10, HEIGHT - 45, WIDTH//2 + 10, HEIGHT - 35)
    else:
        
        render_line(WIDTH//2 - 10, HEIGHT - 45, WIDTH//2 - 10, HEIGHT - 35)
        render_line(WIDTH//2 - 10, HEIGHT - 45, WIDTH//2 + 10, HEIGHT - 40)
        render_line(WIDTH//2 - 10, HEIGHT - 35, WIDTH//2 + 10, HEIGHT - 40)
    
    
    glColor3f(1.0, 0.0, 0.0)
    render_line(WIDTH - 60, HEIGHT - 50, WIDTH - 40, HEIGHT - 30)
    render_line(WIDTH - 60, HEIGHT - 30, WIDTH - 40, HEIGHT - 50)
    
    glEnd()

def detect_collision():
    left_edge = diamond_pos_x - diamond_radius
    right_edge = diamond_pos_x + diamond_radius
    bottom_edge = diamond_pos_y - diamond_radius
    
    basket_left = basket_pos_x
    basket_right = basket_pos_x + basket_w
    basket_top = basket_pos_y + basket_h
    
    horizontal_overlap = left_edge <= basket_right and right_edge >= basket_left
    vertical_overlap = bottom_edge <= basket_top and bottom_edge >= basket_pos_y
    
    return horizontal_overlap and vertical_overlap

def game_loop():
    global diamond_pos_y, fall_velocity, diamond_rgb, diamond_pos_x
    global points, is_over, basket_rgb, prev_time
    global basket_pos_x, auto_mode
    
    curr_time = time.time()
    time_delta = curr_time - prev_time
    prev_time = curr_time  
    
    
    if not is_running or is_over:
        glutPostRedisplay()
        return
    
    
    diamond_pos_y -= fall_velocity * time_delta
    fall_velocity += fall_accel * time_delta
    

    if auto_mode:
        target_center = diamond_pos_x
        current_center = basket_pos_x + basket_w // 2
        diff = target_center - current_center
        
        if abs(diff) > 2:
            displacement = basket_velocity * time_delta
            
            if diff > 0:
                basket_pos_x += min(displacement, diff)
            else:
                basket_pos_x -= min(displacement, -diff)
            
            
            if basket_pos_x < 0:
                basket_pos_x = 0
            elif basket_pos_x + basket_w > WIDTH:
                basket_pos_x = WIDTH - basket_w
    
    
    if detect_collision():
        points += 1
        print(f"Score: {points}")
        diamond_pos_x = random.randint(100, WIDTH - 100)
        diamond_pos_y = HEIGHT - 50
        fall_velocity = 120.0
        diamond_rgb = (
            random.uniform(0.7, 1.0),
            random.uniform(0.7, 1.0),
            random.uniform(0.7, 1.0)
        )
    
    elif diamond_pos_y < 0:
        print(f"Game Over! Final Score: {points}")
        is_over = True
        basket_rgb = (1.0, 0.0, 0.0)
    
    glutPostRedisplay()

def on_arrow_key(key, x, y):
    global basket_pos_x
    
    if is_running and not is_over and not auto_mode:
        if key == GLUT_KEY_LEFT:
            if basket_pos_x > 0:  
                basket_pos_x -= 15
        elif key == GLUT_KEY_RIGHT:
            if basket_pos_x + basket_w < WIDTH: 
                basket_pos_x += 15

def on_key_press(key, x, y):
    global auto_mode
    
    if key == b'c' or key == b'C':
        auto_mode = not auto_mode
        status = "Activated" if auto_mode else "Deactivated"
        print(f"Cheat Mode {status}!")

def on_mouse_click(button, state, x, y):
    global is_running, is_over, points, basket_pos_x, basket_rgb
    global fall_velocity, diamond_pos_x, diamond_pos_y, diamond_rgb, auto_mode
    
    if state == GLUT_DOWN:
        y = HEIGHT - y
        
    
        if 10 <= x <= 70 and HEIGHT - 55 <= y <= HEIGHT - 25:
            print("Starting Over")
            points = 0
            basket_rgb = (1.0, 1.0, 1.0)
            basket_pos_x = (WIDTH - basket_w) // 2
            fall_velocity = 120.0
            diamond_pos_x = random.randint(100, WIDTH - 100)
            diamond_pos_y = HEIGHT - 50
            diamond_rgb = (
                random.uniform(0.7, 1.0),
                random.uniform(0.7, 1.0),
                random.uniform(0.7, 1.0)
            )
            is_over = False
            is_running = True
            auto_mode = False
        
    
        elif WIDTH//2 - 25 <= x <= WIDTH//2 + 25 and HEIGHT - 55 <= y <= HEIGHT - 25:
            if not is_over:
                is_running = not is_running
                status = "Resumed" if is_running else "Paused"
                print(f"Game {status}")
        
        
        elif WIDTH - 70 <= x <= WIDTH - 30 and HEIGHT - 55 <= y <= HEIGHT - 25:
            print(f"Goodbye! Final Score: {points}")
            glutLeaveMainLoop()

def initialize_viewport():
    glViewport(0, 0, WIDTH, HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, WIDTH, 0.0, HEIGHT, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def render_scene():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    initialize_viewport()
    
    render_controls()
    
    if not is_over:
        render_gem()
    
    render_basket()
    
    glFlush()
    glutSwapBuffers()


glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
glutInitWindowSize(WIDTH, HEIGHT)
glutInitWindowPosition(100, 100)
glutCreateWindow(b"Catch The Diamonds")


glutDisplayFunc(render_scene)
glutIdleFunc(game_loop)
glutSpecialFunc(on_arrow_key)
glutMouseFunc(on_mouse_click)
glutKeyboardFunc(on_key_press)

glClearColor(0.0, 0.0, 0.0, 1.0)
glutMainLoop()