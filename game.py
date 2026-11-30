import level1_data
import level2_data
import level3_data
import sys, pygame
from pygame import mixer 


pygame.mixer.pre_init(44100, -16 , 2, 512)
mixer.init()


pygame.init()


#Variable de jeu
tile_size= 50
game_over = 0
menu = True
levels = 1
score = 0
max_levels = 3


ecran_width = 1000
ecran_height = 720
ecran = pygame.display.set_mode((ecran_width,ecran_height))
pygame.display.set_caption("Jump Master")
jeu_active = True
temps = pygame.time.Clock()
ips = 60

#font deffinir
font = pygame.font.SysFont('Chalkduster',100)
font_s = pygame.font.SysFont('Chalkduster',40)
#colour definir
jaune = (255,255,150)
red = ((255,100,10))
green = (0,255,0)



#LES IMAGES
image_mur1 = pygame.image.load("underground.gif")
restart_img = pygame.image.load("restart.png")
start_img = pygame.image.load("start.png")
image_mur2 = pygame.image.load('chateaux.jpg')


#LES SONS
pygame.mixer.music.load('music.wav')
pygame.mixer.music.play(-1 , 0.0, 5000 )
coin_v = pygame.mixer.Sound('coin.wav')
coin_v.set_volume(0.5)
jump_v = pygame.mixer.Sound('jump.wav')
jump_v.set_volume(0.5)
game_over_v = pygame.mixer.Sound('game_over.wav')
game_over_v.set_volume(0.5)
door_v = pygame.mixer.Sound('door.wav')
door_v.set_volume(0.7)


def draw_text(text, font , text_col,x,y):
    image = font.render(text, True, text_col)
    ecran.blit(image,(x, y))
     
    
#fonction pour reset level
def reset_level(levels):
    player.reset(100,500)
    skull_group.empty()
    lava_group.empty()
    exit_group.empty()
    platform_group.empty()
   
   
    #load in level data et  create un  new world
    world = World(level2_data.world_data)
    return world

def reset_level2(levels):
    player.reset(100,500)
    skull_group.empty()
    lava_group.empty()
    exit_group.empty()
    platform_group.empty()
    
    
    #load in level data  et  create un  new world
    world = World(level3_data.world_data)
    return world


# def draw_grid():
#     for line in range(0, 20):
#         pygame.draw.line(screen, (255, 255, 255), (0, line * tile_size), (screen_width, line * tile_size))
#         pygame.draw.line(screen, (255, 255, 255), (line * tile_size, 0), (line * tile_size, screen_height))
     


# PLAYER
class Player():
    def __init__(self, x, y):
        self.reset(x, y)
    
    
    def update(self,game_over):
        tx = 0
       
        ty = 0
        
        walk_cooldown = 5
        
        ecart_col = 60
        
        if game_over == 0:
            #avoir les touches clées
            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE]  and self.jumped == False and self.in_air == False:
                jump_v.play()
                self.vel_y = -15
                self.jumped = True
            
            if key[pygame.K_SPACE] == False:
                self.jumped = False
            
            if key[pygame.K_LEFT]:
                tx -= 5
                self.counter +=1
                self.direction = -1
            
            if key[pygame.K_RIGHT]:
                tx += 5
                self.counter +=1
                self.direction = 1
            if key[pygame.K_LEFT] == False and key[pygame.K_RIGHT] == False:
                self.counter = 0
                self.index = 0
                if self.direction == 1:
                    self.image = self.images_droite[self.index]
                if self.direction == -1:
                    self.image = self.images_gauche[self.index]
            
            
            #Animation
            
            #augmente de 1 dans la liste
            if self.counter > walk_cooldown:
                    self.counter = 0
                    self.index+=1
                    if self.index >= len(self.images_droite):
                        self.index= 0
                    
                    if self.direction == 1:
                        self.image = self.images_droite[self.index]
                    
                    if self.direction == -1:
                        self.image = self.images_gauche[self.index]
                
                
            #ajouter gravité
            self.vel_y += 1
            
            if self.vel_y > 10:
                self.vel_y = 10
            ty += self.vel_y

            #verification de toute les collisions
            #verifier si il est en l'air
            self.in_air = True
            for tile in world.tile_list:
                #regarder pour collision en x direction
                if tile[1].colliderect(self.rect.x + tx, self.rect.y, self.width, self.height):
                    tx = 0
                #regarder pour collision  y direction
                if tile[1].colliderect(self.rect.x, self.rect.y + ty, self.width, self.height):
                    #check si below the ground jumping
                    if self.vel_y < 0:
                        ty = tile[1].bottom - self.rect.top
                        self.vel_y = 0
                    #check si en haut the ground falling
                    elif self.vel_y >= 0:
                        ty = tile[1].top - self.rect.bottom
                        self.vel_y = 0
                        self.in_air = False
            #collision avec ennemi
            if pygame.sprite.spritecollide(self, skull_group, False):
                game_over = -1
                game_over_v.play()
            #collison avec lave    
            if pygame.sprite.spritecollide(self, lava_group, False):
                game_over = -1
                game_over_v.play()
            #collison pour arriver au 2eme niveau
            if pygame.sprite.spritecollide(self, exit_group, False):
                game_over = 1
                door_v.play()
            # collision pour  arriver au 3eme niveaux
            if game_over == 1 and pygame.sprite.spritecollide(self, exit_group, False) and levels==2:
                game_over = 2
            
            if game_over == 2 and pygame.sprite.spritecollide(self, exit_group, False) and levels==3:
                game_over = 3
                
            
            #voir les collisons avec platform qui bouge
            for platform in platform_group:

                if platform.rect.colliderect(self.rect.x + tx, self.rect.y, self.width, self.height):
                    tx = 0
                if platform.rect.colliderect(self.rect.x , self.rect.y + ty, self.width, self.height):
                    #regarde si en-dessous de la platfrome
                    if abs((self.rect.top + ty) - platform.rect.bottom) < ecart_col:
                        self.vel_y = 0
                        ty = platform.rect.bottom - self.rect.top
                        
                    elif abs((self.rect.bottom + ty) - platform.rect.top) < ecart_col:
                        self.rect.bottom = platform.rect.top - 1
                        self.in_air = False
                        ty = 0
                        
                    if platform.move_x != 0:
                        self.rect.x+=platform.move_direction
                        
                     
            #update player coordinates
            self.rect.x += tx
            self.rect.y += ty

            if self.rect.bottom > ecran_height:
                self.rect.bottom = ecran_height
                ty = 0
            
            
        #pour bougeret faire l'animation du game over    
        elif game_over == -1:
            self.image = self.dead_image
            draw_text("GAME OVER",font,red,(ecran_width // 2) - 350,(ecran_height // 2) - 200)
            if self.rect.y > 200:
                self.rect.y -= 5
        
        
        #mettre le player sur l'ecran
        ecran.blit(self.image, self.rect)
      


        return game_over

    
    def reset(self, x, y):
            self.images_droite = []
            self.images_gauche = []
            self.index = 0
            #animation
            self.counter = 0
            for num in range(0, 3):
                img_droite = pygame.image.load(f'perso{num}.png')
                img_droite = pygame.transform.scale(img_droite, (50,60 ))
                img_gauche = pygame.transform.flip(img_droite, True , False )
                self.images_droite.append(img_droite)
                self.images_gauche.append(img_gauche)
            self.dead_image = pygame.image.load("ghost1.png")
            self.image = self.images_droite[self.index]
            self.rect = self.image.get_rect()
            self.rect.x = x
            self.rect.y = y
            self.width = self.image.get_width()
            self.height = self.image.get_height()
            self.vel_y = 0
            self.jumped = False
            self.direction = 0
            self.in_air = True
            

class Button():
    def __init__(self,x,y,image):
        self.image = image
        self.rect  = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.clicked = False
        
    def draw(self):
        action = False
        #avoir les positons
        pos = pygame.mouse.get_pos()
        # checker la pos mouse si sur le button restart et quelle button
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
        #car je vient de clicker dessus
                action = True
                self.clicked = True
        #si je relache mon mouse button    
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        
        # button dessiner
        ecran.blit(self.image, self.rect)
        
        return action



#WORLD DATA      
class World():
    def __init__(self, data):
        self.tile_list = []

        #charger les images
        stonebase_img = pygame.image.load('stonebase.png')
        stoneright_img = pygame.image.load('stoneright.png')
        stoneleft_img = pygame.image.load('stoneleft.png')
        
        #Le jeu des tiles
        row_count = 0
        for row in data:
            col_count = 0
            for tile in row:
                if tile == 1:
                    img = pygame.transform.scale(stonebase_img, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                if tile == 2:
                    exit = Exit(col_count * tile_size, row_count * tile_size - (tile_size // 2))
                    exit_group.add(exit)    
                if tile == 3:
                    img = pygame.transform.scale(stoneright_img, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                if tile == 4:
                    img = pygame.transform.scale(stoneleft_img, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                if tile == 5:
                    skull = Enemy(col_count * tile_size, row_count * tile_size + 5)
                    skull_group.add(skull)
                if tile == 6:
                    lava = Lava(col_count * tile_size, row_count * tile_size)
                    lava_group.add(lava)
                if tile == 7:
                    coin = Coin(col_count * tile_size + (tile_size // 2), row_count * tile_size + (tile_size // 2))
                    coin_group.add(coin)
                if tile == 8:
                    platform = Platform(col_count * tile_size, row_count * tile_size,1,0)
                    platform_group.add(platform)
                if tile == 9:
                    platform = Platform(col_count * tile_size, row_count * tile_size,0,1)
                    platform_group.add(platform)
                col_count += 1
            row_count += 1

    def draw(self):
        for tile in self.tile_list:
            ecran.blit(tile[0], tile[1])

#Appelle de cette classe sprite groupe
class Enemy(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        imag = pygame.image.load('ennemy0.png')
        self.image = pygame.transform.scale(imag,(tile_size,tile_size))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_direction = 1
        self.move_counter = 0

    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        #converti en positif la valeur (abs)
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1

class Lava(pygame.sprite.Sprite):
     def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('lava.png')
        self.image = pygame.transform.scale(img, (tile_size, tile_size))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_direction = 1
        self.move_counter = 0


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, move_x , move_y ):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('platform2.png')
        self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_counter = 0
        self.move_direction = 1
        self.move_x = move_x
        self.move_y = move_y
        
   
    def update(self):
        self.rect.x += self.move_direction * self.move_x
        self.rect.y += self.move_direction * self.move_y
        self.move_counter += 1
        #converti en positif la valeur (abs)
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1
        
   
  



class Coin(pygame.sprite.Sprite):
     def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('coin.png')
        self.image = pygame.transform.scale(img, (tile_size // 2, tile_size // 2))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)



class Exit(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('Porte0.png')
        self.image = pygame.transform.scale(img, (tile_size, int(tile_size * 1.5)))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        



skull_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()
lava_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()

#cree fausse piece sur l ecran pour image sur conteure
score_coin = Coin(tile_size // 2, tile_size // 2)
coin_group.add(score_coin)


#charger le data du nivau 
world = World(level1_data.world_data)

#creation button DE L'INTERFACE
restart_bouton = Button(ecran_width // 2-100,ecran_height // 2-50,restart_img)

start_bouton = Button(ecran_width // 2-170,ecran_height // 2-100,start_img)


player = Player(100,500)

#BOUCLE DU JEU
x = True
while x:
    temps.tick(ips)
    
    ecran.blit(image_mur1, (0, 0))

    if menu == True:
        if start_bouton.draw():
            menu = False
    else:
        world.draw()
        #constante variable retounable,dans update il regarde pour collision
        
        #arreté mouvemment des ennemies
        
        if game_over == 0:
            platform_group.update()
            skull_group.update()
            #check collision with coin and update the score counter
            if pygame.sprite.spritecollide(player,coin_group,True):
                coin_v.play()
                score += 1
            draw_text("x" + str(score),font_s,jaune,tile_size -5,tile_size - 50 )
            
        skull_group.draw(ecran)
        lava_group.draw(ecran)
        exit_group.draw(ecran)
        coin_group.draw(ecran)
        platform_group.draw(ecran)
        
        game_over = player.update(game_over)
        
        # si joueur est mort
        if game_over ==-1:
            if restart_bouton.draw():
                #appelle le reset pour le joueur
                player.reset(100,500)
                #pour qui soit plus sous forme morte avec l'animation fantome
                game_over = 0
                
        
        
        if game_over == 1:
            #refaire la partie pour aller au prochain niveau du jeu  
            levels += 1
            if levels == 2:
                world_data = []
                world = reset_level(levels)
                game_over = 0
            
        if game_over == 2:
            levels += 1
            if levels == 3:
                world_data = []
                world = reset_level2(levels)
                game_over = 0
#         if game_over == 3:
#             draw_text(f"VOUS AVEZ GAGNE ET FINIS AVEC {score} PIECE",font,green,ecran_height // 2 - 50, ecran_width // 2 - 200)
           
    for event in pygame.event.get():
        if event.type ==pygame.QUIT:
            x = False
            sys.exit()
        
    pygame.display.update()
    temps.tick(60)
    

            