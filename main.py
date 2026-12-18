import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simulateur de poissons")

# Paramètres des poissons
Fish_size = 10
nb_Fishes = 150
speed = 1.7

#repultion
rep_radius = Fish_size * 2   # zone de répultion entre poissons
wall_margine = 20                       # zone de répultion près des murs
rep_coef = 0.3                         # force de l'esquive entre poissons
wall_coef = 0.4                    # force de l'esquive des murs (réglable séparément)

#attraction
att_radius = Fish_size * 8             # zone d'attraction entre poissons
att_coef = 0.2                         # force de l'attraction entre poissons

#alignement
ali_radius = Fish_size * 3             # zone d'alignement entre poissons
ali_coef = 0.1                        # force de l'alignement entre poissons

#bruit
noize_coef = 0.2

#eau
reflection = pygame.transform.scale(pygame.image.load("reflection2.png").convert_alpha(), (WIDTH, HEIGHT))
font = pygame.transform.scale(pygame.image.load("font.jpeg").convert(), (WIDTH, HEIGHT))



def normalize_vec(x, y):
    norme = math.sqrt(x**2 + y**2)
    if norme < 1e-9:
        return 0.0, 0.0            # vecteur nul : pas de division par zéro
    return x / norme, y / norme

class Fish:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        self.dx = math.cos(angle)
        self.dy = math.sin(angle)
        self.new_dx = self.dx
        self.new_dy = self.dy

    def draw(self):
        #pygame.draw.circle(screen, WHITE, (self.x, self.y), Fish_size + 1)
        pygame.draw.circle(screen, self.color, (self.x, self.y), Fish_size)
        pygame.draw.line(screen, self.color, (self.x, self.y),
                         (self.x + self.dx * (-Fish_size * 2.5),
                          self.y + self.dy * (-Fish_size * 2.5)), 1)

    def move(self):
        self.x += self.dx * speed
        self.y += self.dy * speed
        # Filet de sécurité : à retirer quand les murs fonctionnent seuls
        """self.x = max(Fish_size, min(WIDTH - Fish_size, self.x))
        self.y = max(Fish_size, min(HEIGHT - Fish_size, self.y))"""

    def update_direction(self):
        self.dx = self.new_dx
        self.dy = self.new_dy

    def side_vector(self, vx, vy):
        """Vecteur perpendiculaire à la direction, du côté opposé à (vx, vy)."""
        signe = self.dx * vy - self.dy * vx
        if signe < 0:
            return -self.dy, self.dx
        return self.dy, -self.dx       # signe == 0 : côté par défaut

    def repulsion_from(self, other):
        ox, oy = self.side_vector(other.x - self.x, other.y - self.y)
        ux, uy = normalize_vec(self.x - other.x, self.y - other.y)
        return normalize_vec(ux + ox, uy + oy)

    def walls_push(self):
        """Poussée totale des murs : normales pondérées + une seule esquive latérale."""
        # Distances signées bord du poisson / mur (négatives si dépassement)
        left = self.x - Fish_size
        right = WIDTH - self.x - Fish_size
        top = self.y - Fish_size
        bottom = HEIGHT - self.y - Fish_size

        nx, ny = 0.0, 0.0
        if left < wall_margine:
            nx += min(1, 1 - left / wall_margine)
        if right < wall_margine:
            nx -= min(1, 1 - right / wall_margine)
        if top < wall_margine:
            ny += min(1, 1 - top / wall_margine)
        if bottom < wall_margine:
            ny -= min(1, 1 - bottom / wall_margine)

        force = math.hypot(nx, ny)
        if force == 0:
            return 0.0, 0.0

        # Le mur est du côté opposé à la normale (-nx, -ny)
        px, py = self.side_vector(-nx, -ny)
        lateral = min(1, force)        # l'esquive s'éteint progressivement
        return nx + px * lateral, ny + py * lateral

def debug():
    n = len(Fishes)

    # Murs
    dehors = 0
    depassement_max = 0.0

    # Paires
    contacts = 0          # centres à moins de 2 * Fish_size
    ecrases = 0           # centres à moins de Fish_size (poissons l'un sur l'autre)
    somme_plus_proche = 0.0
    isoles = 0            # aucun voisin dans la portée de cohésion

    # Directions
    somme_dx = 0.0
    somme_dy = 0.0
    somme_norme = 0.0

    portee_cohesion = att_radius + 2 * Fish_size   # en distance entre centres

    for i in range(n):
        a = Fishes[i]

        # Sortie d'écran (centre hors de la fenêtre)
        d = max(-a.x, a.x - WIDTH, -a.y, a.y - HEIGHT)
        if d > 0:
            dehors += 1
            depassement_max = max(depassement_max, d)

        # Distances aux autres poissons
        plus_proche = float("inf")
        for j in range(n):
            if i == j:
                continue
            b = Fishes[j]
            dist = math.hypot(a.x - b.x, a.y - b.y)
            if dist < plus_proche:
                plus_proche = dist
            if j > i:                      # chaque paire comptée une seule fois
                if dist < 2 * Fish_size:
                    contacts += 1
                if dist < Fish_size:
                    ecrases += 1

        somme_plus_proche += plus_proche
        if plus_proche > portee_cohesion:
            isoles += 1

        # Directions
        somme_dx += a.dx
        somme_dy += a.dy
        somme_norme += math.hypot(a.dx, a.dy)

    ordre = math.hypot(somme_dx / n, somme_dy / n)
    bruit = 1 / math.sqrt(n)

    print(
        f"FPS: {clock.get_fps():.1f}\n"
        f"  murs      | dehors: {dehors} | dépassement max: {depassement_max:.1f}\n"
        f"  contacts  | paires < 2R: {contacts} | paires < R (écrasées): {ecrases}\n"
        f"  densité   | distance moyenne au plus proche: {somme_plus_proche / n:.1f}"
        f" | isolés: {isoles}\n"
        f"  direction | ordre: {ordre:.3f} (bruit attendu ~{bruit:.3f})"
        f" | norme moyenne: {somme_norme / n:.3f}\n"
    )


# Création des poissons à des endroits aléatoires et différents
Fishes = []
l = WIDTH - 2 * Fish_size
h = HEIGHT - 2 * Fish_size

for i in random.sample(range(l * h), nb_Fishes):
    color = random.randint(45, 195)
    Fishes.append(Fish(Fish_size + i % l, Fish_size + i // l, (color,color,color)))

clock = pygame.time.Clock()
running = True
frame = 0
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.blit(font, (0, 0))
    frame += 1
    if frame >= 300:
        debug()
        frame = 0

    for fish in Fishes:
        fish.move()

    for fish in Fishes:
        rep_sumx = 0.0
        rep_sumy = 0.0

        att_sumx = 0.0
        att_sumy = 0.0
        att_neighbors = 0
        
        ali_sumx = 0.0
        ali_sumy = 0.0
        ali_neighbors = 0

        for other in Fishes:
            if other is not fish:
                distance = math.hypot(fish.x - other.x, fish.y - other.y) - Fish_size * 2
                if distance < rep_radius:
                    w = min(1, 1 - distance / rep_radius)
                    r = fish.repulsion_from(other)
                    rep_sumx += r[0] * w
                    rep_sumy += r[1] * w

                if distance < ali_radius:
                    ali_sumx += other.dx
                    ali_sumy += other.dy
                    ali_neighbors += 1
                        
                if distance < att_radius:
                        att_sumx += other.x
                        att_sumy += other.y
                        att_neighbors += 1

        
        wx, wy = fish.walls_push()
        
        new_dx = fish.dx + rep_coef * rep_sumx + wall_coef * wx
        new_dy = fish.dy + rep_coef * rep_sumy + wall_coef * wy

    

        if ali_neighbors != 0:
            moydx = ali_sumx / ali_neighbors
            moydy = ali_sumy / ali_neighbors

            new_dx += moydx * ali_coef
            new_dy += moydy * ali_coef
        if att_neighbors != 0:
            moyx = att_sumx / att_neighbors
            moyy = att_sumy / att_neighbors
            dx_center = (moyx - fish.x) / (att_radius + 2 * Fish_size)
            dy_center = (moyy - fish.y) / (att_radius + 2 * Fish_size)

            new_dx += dx_center * att_coef
            new_dy += dy_center * att_coef


        new_dx, new_dy = normalize_vec(new_dx, new_dy)
        if new_dx == 0 and new_dy == 0:      # cas limite : on garde la direction
            new_dx, new_dy = fish.dx, fish.dy

        #bruit
        noize = random.uniform(- noize_coef/2, noize_coef/2)

        new_dx = new_dx * math.cos(noize) - new_dx * math.sin(noize)  
        new_dy = new_dy * math.sin(noize) + new_dy * math.cos(noize)


        fish.new_dx = new_dx
        fish.new_dy = new_dy


    for fish in Fishes:
        fish.update_direction()

    for fish in Fishes:
        fish.draw()
        
    screen.blit(reflection, (0, 0))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()