from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random
import time

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
GRID_LENGTH = 600
FOVY = 120

player_pos = [0, 0, 0]
player_angle = 0
camera_pos = [0, 500, 500]
camera_angle = 0  # For rotating camera around the scene
camera_mode = 0

cheat_mode = False
auto_follow_gun = False  # V key feature
game_over = False
score = 0
lives = 5  # Fixed: Start with 5 lives
bullets_missed = 0
max_bullets_missed = 10
gun_tip_pos = [0, 0, 0]
enemies = []
bullets = []

colors = [
    (1, 0.2, 0.2), (0.2, 1, 0.2), (0.2, 0.2, 1), (1, 1, 0.2),
    (0.2, 1, 1), (1, 0.2, 1), (1, 0.6, 0.2), (0.6, 0.2, 1)
]

class Bullet:
    def __init__(self, x, y, z, angle):
        self.x = x
        self.y = y
        self.z = z
        self.angle = angle
        self.speed = 10
        self.created_time = time.time()

    def move(self):
        angle_rad = math.radians(self.angle)
        self.x += math.sin(angle_rad) * self.speed
        self.z -= math.cos(angle_rad) * self.speed

    def draw(self):
        glColor3f(1, 1, 0)
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glutSolidCube(10)
        glPopMatrix()

class Enemy:
    def __init__(self):
        self.pulse_direction = 1
        self.pulse_speed = 0.3
        self.min_size = 20
        self.max_size = 30
        self.respawn()

    def respawn(self):
        edge = random.choice(['top', 'bottom', 'left', 'right'])
        if edge == 'top':
            self.x = random.randint(-GRID_LENGTH, GRID_LENGTH)
            self.z = -GRID_LENGTH
        elif edge == 'bottom':
            self.x = random.randint(-GRID_LENGTH, GRID_LENGTH)
            self.z = GRID_LENGTH
        elif edge == 'left':
            self.x = -GRID_LENGTH
            self.z = random.randint(-GRID_LENGTH, GRID_LENGTH)
        else:
            self.x = GRID_LENGTH
            self.z = random.randint(-GRID_LENGTH, GRID_LENGTH)
        self.size = random.randint(self.min_size, self.max_size)
        self.speed = random.uniform(0.5, 1.5)
        self.color = random.choice(colors)

    def move(self):
        dx = player_pos[0] - self.x
        dz = player_pos[2] - self.z
        dist = math.sqrt(dx**2 + dz**2)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.z += (dz / dist) * self.speed
        self.size += self.pulse_direction * self.pulse_speed
        if self.size > self.max_size or self.size < self.min_size:
            self.pulse_direction *= -1

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glColor3f(1.0, 0.0, 0.0)
        glutSolidSphere(self.size, 20, 20)
        glTranslatef(0, self.size * 1.5, 0)
        glColor3f(0.0, 0.0, 0.0)
        glutSolidSphere(self.size * 0.5, 20, 20)
        glPopMatrix()

def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT
    WINDOW_WIDTH = width
    WINDOW_HEIGHT = height
    if height == 0:
        height = 1
    glViewport(0, 0, width, height)

def draw_grid():
    tile_size = 50
    for x in range(-GRID_LENGTH, GRID_LENGTH, tile_size):
        for z in range(-GRID_LENGTH, GRID_LENGTH, tile_size):
            if (x // tile_size + z // tile_size) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)
            else:
                glColor3f(0.8, 0.6, 0.9)
            glBegin(GL_QUADS)
            glVertex3f(x, 0, z)
            glVertex3f(x + tile_size, 0, z)
            glVertex3f(x + tile_size, 0, z + tile_size)
            glVertex3f(x, 0, z + tile_size)
            glEnd()
    glColor3f(1, 1, 1)
   
    glBegin(GL_LINE_LOOP)
    glVertex3f(-GRID_LENGTH, 0.1, -GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 0.1, -GRID_LENGTH)
    glVertex3f(GRID_LENGTH, 0.1, GRID_LENGTH)
    glVertex3f(-GRID_LENGTH, 0.1, GRID_LENGTH)
    glEnd()

def draw_boundaries():
    wall_height = 100
    wall_thickness = 5
    glColor3f(0.2, 0.2, 1)
    glPushMatrix()
    glTranslatef(0, wall_height / 2, -GRID_LENGTH)
    glScalef(GRID_LENGTH * 2, wall_height, wall_thickness)
    glutSolidCube(1)
    glPopMatrix()
    glColor3f(0.2, 1, 0.2)
    glPushMatrix()
    glTranslatef(0, wall_height / 2, GRID_LENGTH)
    glScalef(GRID_LENGTH * 2, wall_height, wall_thickness)
    glutSolidCube(1)
    glPopMatrix()
    glColor3f(1, 1, 1)
    glPushMatrix()
    glTranslatef(-GRID_LENGTH, wall_height / 2, 0)
    glScalef(wall_thickness, wall_height, GRID_LENGTH * 2)
    glutSolidCube(1)
    glPopMatrix()
    glColor3f(0.7, 0.95, 0.7)
    glPushMatrix()
    glTranslatef(GRID_LENGTH, wall_height / 2, 0)
    glScalef(wall_thickness, wall_height, GRID_LENGTH * 2)
    glutSolidCube(1)
    glPopMatrix()

def draw_player():
    global gun_tip_pos
    glPushMatrix()
    glTranslatef(*player_pos)
    glRotatef(player_angle, 0, 1, 0)
    
    
    if game_over:
        glTranslatef(0, 20, 0)  
        glRotatef(90, 0, 0, 1)  
        glTranslatef(0, -20, 0)
    
 
    glPushMatrix()
    glColor3f(0.3, 0.6, 0.3)
    glScalef(1.0, 1.5, 0.5)
    glutSolidCube(40)
    glPopMatrix()
    
  
    glPushMatrix()
    glColor3f(0.9, 0.7, 0.5)
    glTranslatef(0, 50, 0)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()
    
    
    for side in [-1, 1]:
        glPushMatrix()
        glTranslatef(side * 20, 30, 0)
        glPushMatrix()
        glColor3f(0.9, 0.7, 0.5)
        glScalef(0.5, 1.5, 0.5)
        glutSolidCube(20)
        glPopMatrix()
        
        # Gun on right arm
        if side == 1:
            glPushMatrix()
            glTranslatef(0, -15, -15)
            glRotatef(45, 1, 0, 0)
            glPushMatrix()
            glColor3f(0.6, 0.6, 0.6)
            glScalef(0.5, 0.5, 3.5)
            glutSolidCube(20)
            
            # Calculate gun tip position
            gun_tip_pos = [
                player_pos[0] + 20 * math.sin(math.radians(player_angle)) - 15 * math.cos(math.radians(player_angle)),
                player_pos[1] + 15,
                player_pos[2] - 20 * math.cos(math.radians(player_angle)) - 15 * math.sin(math.radians(player_angle))
            ]
            glPopMatrix()
            glPopMatrix()
        glPopMatrix()
    
    # Legs
    for leg in [-1, 1]:
        glPushMatrix()
        glColor3f(0, 0, 1)
        glTranslatef(leg * 10, -30, 0)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 7, 5, 30, 10, 10)
        glPopMatrix()
    
    glPopMatrix()

def draw_text(x, y, text):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_stroke_text(x, y, z, text, scale=0.4):
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(scale, scale, scale)
    glColor3f(1, 0.8, 0.2)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
    glPopMatrix()

def detect_collisions():
    global score, bullets_missed, lives
    for bullet in bullets[:]:
        if time.time() - bullet.created_time > 5:
            bullets.remove(bullet)
            bullets_missed += 1
            continue
        for enemy in enemies:
            dx = enemy.x - bullet.x
            dz = enemy.z - bullet.z
            dist_sq = dx**2 + dz**2
            if dist_sq < (enemy.size + 10)**2:
                bullets.remove(bullet)
                enemy.respawn()
                score += 1
                break
        else:
            if abs(bullet.x) > GRID_LENGTH or abs(bullet.z) > GRID_LENGTH:
                bullets.remove(bullet)
                bullets_missed += 1
    
    for enemy in enemies:
        dx = enemy.x - player_pos[0]
        dz = enemy.z - player_pos[2]
        dist_sq = dx**2 + dz**2
        if dist_sq < (enemy.size + 20)**2:
            lives -= 1
            enemy.respawn()

def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = WINDOW_WIDTH / max(1, WINDOW_HEIGHT)
    gluPerspective(FOVY, aspect, 1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if camera_mode == 0:
        # Third-person mode with rotation
        radius = 700
        cam_x = radius * math.sin(math.radians(camera_angle))
        cam_z = radius * math.cos(math.radians(camera_angle))
        gluLookAt(
            cam_x, camera_pos[1], cam_z,
            0, 0, 0,
            0, 1, 0
        )
    else:
        # First-person mode
        x, y, z = player_pos
        eye_y = y + 70
        
        # Camera follows gun direction
        angle_rad = math.radians(player_angle)
        look_x = x + math.sin(angle_rad) * 100
        look_z = z - math.cos(angle_rad) * 100
        
        gluLookAt(
            x, eye_y, z,
            look_x, eye_y, look_z,
            0, 1, 0
        )

def keyboard(key, x, y):
    global player_angle, cheat_mode, auto_follow_gun, score, lives, bullets_missed, game_over
    move_speed = 10
    angle_rad = math.radians(player_angle)
    
    if key == b'w':
        player_pos[0] += math.sin(angle_rad) * move_speed
        player_pos[2] -= math.cos(angle_rad) * move_speed
    elif key == b's':
        player_pos[0] -= math.sin(angle_rad) * move_speed
        player_pos[2] += math.cos(angle_rad) * move_speed
    elif key == b'a':
        player_angle -= 5
    elif key == b'd':
        player_angle += 5
    elif key == b'c':
        cheat_mode = not cheat_mode
        if not cheat_mode:
            auto_follow_gun = False  # Disable auto follow when cheat mode is off
    elif key == b'v':
        # V key only works when cheat mode is active and in first-person mode
        if cheat_mode and camera_mode == 1:
            auto_follow_gun = not auto_follow_gun
    elif key == b'r':
        # Reset game
        score = 0
        lives = 5
        bullets_missed = 0
        player_pos[0] = 0
        player_pos[2] = 0
        player_angle = 0
        game_over = False
        cheat_mode = False
        auto_follow_gun = False
        for e in enemies:
            e.respawn()
        bullets.clear()
    
    # Keep player within boundaries
    player_pos[0] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[0]))
    player_pos[2] = max(-GRID_LENGTH + 20, min(GRID_LENGTH - 20, player_pos[2]))

def special(key, x, y):
    global camera_pos, camera_angle
    
    if key == GLUT_KEY_UP:
        camera_pos[1] += 10  # Move camera up
    elif key == GLUT_KEY_DOWN:
        camera_pos[1] -= 10  # Move camera down
    elif key == GLUT_KEY_LEFT:
        camera_angle -= 5  # Rotate camera left
    elif key == GLUT_KEY_RIGHT:
        camera_angle += 5  # Rotate camera right

def mouse(button, state, x, y):
    global gun_tip_pos, camera_mode
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not game_over:
        bullets.append(Bullet(
            gun_tip_pos[0], 
            gun_tip_pos[1], 
            gun_tip_pos[2], 
            player_angle
        ))
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        camera_mode = 1 - camera_mode

def display():
    global game_over
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    setup_camera()
    draw_grid()
    draw_boundaries()
    draw_player()
    
    for enemy in enemies:
        enemy.draw()
    
    for bullet in bullets:
        bullet.draw()
    
    if not game_over:
        for enemy in enemies:
            enemy.move()
        for bullet in bullets:
            bullet.move()
        detect_collisions()
        
        if lives <= 0 or bullets_missed >= max_bullets_missed:
            game_over = True
    

    draw_text(10, WINDOW_HEIGHT - 30, f"Score: {score}  Lives: {lives}  Missed: {bullets_missed}/10")
    
    if cheat_mode:
        draw_text(10, WINDOW_HEIGHT - 60, "CHEAT MODE ACTIVE")
        if auto_follow_gun and camera_mode == 1:
            draw_text(10, WINDOW_HEIGHT - 90, "AUTO FOLLOW: ON")
    
    if game_over:
        draw_stroke_text(player_pos[0] - 150, 100, 0, "GAME OVER", 0.5)
    
    glutSwapBuffers()

def idle():
    global game_over, player_angle
    
    if not game_over and cheat_mode:
        player_angle += 2
        angle_rad = math.radians(player_angle)
        px, pz = player_pos[0], player_pos[2]
        
        
        for enemy in enemies:
            dx = enemy.x - px
            dz = enemy.z - pz
            dist = math.sqrt(dx**2 + dz**2)
            
            if dist < 400:  
                enemy_angle = math.degrees(math.atan2(dx, -dz))
                angle_diff = abs((enemy_angle - player_angle + 180) % 360 - 180)
                
                if angle_diff < 10:  
                    gun_x = px + 30 * math.sin(angle_rad)
                    gun_y = player_pos[1] + 30
                    gun_z = pz - 30 * math.cos(angle_rad)
                    bullets.append(Bullet(gun_x, gun_y, gun_z, enemy_angle))
    
    glutPostRedisplay()

def init():
    global gun_tip_pos
    glClearColor(0, 0, 0, 1)
    glEnable(GL_DEPTH_TEST)  
    
    gun_tip_pos = [0, 0, 0]
    for _ in range(5):
        enemies.append(Enemy())

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutCreateWindow(b"Shooting Game") 
    glutReshapeFunc(reshape)
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special)
    glutMouseFunc(mouse)
    init()
    glutMainLoop()

if __name__ == '__main__':
    main()