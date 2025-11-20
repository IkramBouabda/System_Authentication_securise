import hashlib
import random
import re
import time
import os
from colorama import Fore, Back, Style, init

# Initialiser colorama
init(autoreset=True)

FICHIER_PASSWORDS = "password.txt"

def generer_salt():
    """Génère un salt de 5 chiffres aléatoires"""
    return str(random.randint(10000, 99999))

def hasher_password(password, salt):
    """Hash le mot de passe avec le salt en utilisant SHA256"""
    return hashlib.sha256((password + salt).encode()).hexdigest()

def valider_username(username):
    """Valide que le username contient exactement 5 caractères minuscules"""
    pattern = r'^[a-z]{5}$'
    return bool(re.match(pattern, username))

def valider_password(password):
    """Valide que le password contient 8 caractères avec minuscules, majuscules et chiffres"""
    if len(password) != 8:
        return False
    
    a_minuscule = bool(re.search(r'[a-z]', password))
    a_majuscule = bool(re.search(r'[A-Z]', password))
    a_chiffre = bool(re.search(r'[0-9]', password))
    
    return a_minuscule and a_majuscule and a_chiffre

def charger_utilisateurs():
    """Charge les utilisateurs depuis le fichier password.txt"""
    utilisateurs = {}
    if os.path.exists(FICHIER_PASSWORDS):
        with open(FICHIER_PASSWORDS, 'r') as f:
            for ligne in f:
                ligne = ligne.strip()
                if ligne:
                    parties = ligne.split('|')
                    if len(parties) == 3:
                        username, salt, hash_pwd = parties
                        utilisateurs[username] = {'salt': salt, 'hash': hash_pwd, 'banni': False}
                    elif len(parties) == 4 and parties[3] == 'BANNI':
                        username, salt, hash_pwd, _ = parties
                        utilisateurs[username] = {'salt': salt, 'hash': hash_pwd, 'banni': True}
    return utilisateurs

def sauvegarder_utilisateur(username, salt, hash_pwd):
    """Sauvegarde un nouvel utilisateur dans le fichier"""
    with open(FICHIER_PASSWORDS, 'a') as f:
        f.write(f"{username}|{salt}|{hash_pwd}\n")

def marquer_comme_banni(username):
    """Marque un utilisateur comme banni dans le fichier"""
    utilisateurs = charger_utilisateurs()
    utilisateurs[username]['banni'] = True
    
    with open(FICHIER_PASSWORDS, 'w') as f:
        for user, data in utilisateurs.items():
            if data['banni']:
                f.write(f"{user}|{data['salt']}|{data['hash']}|BANNI\n")
            else:
                f.write(f"{user}|{data['salt']}|{data['hash']}\n")

def signup():
    """Fonction d'inscription"""
    print(f"\n{Fore.CYAN}{'='*40}")
    print(f"{Fore.CYAN}{'SIGNUP':^40}")
    print(f"{Fore.CYAN}{'='*40}{Style.RESET_ALL}")
    
    while True:
        username = input(f"{Fore.YELLOW}Username (5 lettres minuscules): {Style.RESET_ALL}").strip()
        
        if not valider_username(username):
            print(f"{Fore.RED} Username invalide! Doit contenir exactement 5 lettres minuscules.{Style.RESET_ALL}")
            continue
        
        utilisateurs = charger_utilisateurs()
        if username in utilisateurs:
            print(f"{Fore.RED} Ce username existe déjà!{Style.RESET_ALL}")
            continue
        
        break
    
    while True:
        password = input(f"{Fore.YELLOW}Password (8 caractères: minuscules, majuscules, chiffres): {Style.RESET_ALL}").strip()
        
        if not valider_password(password):
            print(f"{Fore.RED} Password invalide! Doit contenir 8 caractères avec minuscules, majuscules et chiffres.{Style.RESET_ALL}")
            continue
        
        break
    
    salt = generer_salt()
    hash_pwd = hasher_password(password, salt)
    
    sauvegarder_utilisateur(username, salt, hash_pwd)
    
    print(f"\n{Fore.GREEN} Compte créé avec succès!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}   Username: {Fore.WHITE}{username}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}   Salt généré: {Fore.WHITE}{salt}{Style.RESET_ALL}")

def signin():
    """Fonction de connexion avec système de blocage progressif"""
    print(f"\n{Fore.CYAN}{'='*40}")
    print(f"{Fore.CYAN}{'SIGNIN':^40}")
    print(f"{Fore.CYAN}{'='*40}{Style.RESET_ALL}")
    
    username = input(f"{Fore.YELLOW}Username: {Style.RESET_ALL}").strip()
    
    utilisateurs = charger_utilisateurs()
    
    if username not in utilisateurs:
        print(f"{Fore.RED} Utilisateur non trouvé!{Style.RESET_ALL}")
        return
    
    if utilisateurs[username]['banni']:
        print(f"{Fore.RED}{Back.WHITE} Ce compte est BANNI définitivement!{Style.RESET_ALL}")
        return
    
    salt = utilisateurs[username]['salt']
    hash_correct = utilisateurs[username]['hash']
    
    niveaux_blocage = [
        {'tentatives': 3, 'duree': 5},
        {'tentatives': 3, 'duree': 10},
        {'tentatives': 3, 'duree': 15},
        {'tentatives': 3, 'duree': 20}
    ]
    
    niveau_actuel = 0
    tentatives_restantes = niveaux_blocage[niveau_actuel]['tentatives']
    
    while niveau_actuel < len(niveaux_blocage):
        password = input(f"{Fore.YELLOW}Password {Fore.MAGENTA}(tentatives restantes: {tentatives_restantes}){Fore.YELLOW}: {Style.RESET_ALL}").strip()
        hash_saisi = hasher_password(password, salt)
        
        if hash_saisi == hash_correct:
            print(f"\n{Fore.GREEN}{Back.BLACK} Connexion réussie! Bienvenue! {Style.RESET_ALL}\n")
            return
        
        tentatives_restantes -= 1
        
        if tentatives_restantes == 0:
            if niveau_actuel < len(niveaux_blocage) - 1:
                duree = niveaux_blocage[niveau_actuel]['duree']
                print(f"\n{Fore.RED} Password incorrect! Compte bloqué pour {Fore.YELLOW}{duree} secondes{Fore.RED}...{Style.RESET_ALL}")
                
                for i in range(duree, 0, -1):
                    print(f"{Fore.YELLOW}   Déblocage dans {i}s...{Style.RESET_ALL}", end='\r')
                    time.sleep(1)
                print()
                
                niveau_actuel += 1
                tentatives_restantes = niveaux_blocage[niveau_actuel]['tentatives']
                print(f"{Fore.GREEN} Déblocage... Vous avez {Fore.CYAN}{tentatives_restantes}{Fore.GREEN} nouvelles tentatives.{Style.RESET_ALL}\n")
            else:
                duree = niveaux_blocage[niveau_actuel]['duree']
                print(f"\n{Fore.RED} Password incorrect! Compte bloqué pour {Fore.YELLOW}{duree} secondes{Fore.RED}...{Style.RESET_ALL}")
                
                for i in range(duree, 0, -1):
                    print(f"{Fore.YELLOW}   Déblocage dans {i}s...{Style.RESET_ALL}", end='\r')
                    time.sleep(1)
                print()
                
                print(f"\n{Fore.RED}{Back.WHITE} COMPTE BANNI DÉFINITIVEMENT après trop de tentatives! {Style.RESET_ALL}\n")
                marquer_comme_banni(username)
                return
        else:
            print(f"{Fore.RED} Password incorrect!{Style.RESET_ALL}")

def menu_principal():
    """Boucle principale du programme"""
    print(f"\n{Fore.CYAN}{Back.BLACK}{'='*50}")
    print(f"{Fore.YELLOW}{Back.BLACK}{'SYSTÈME D\'AUTHENTIFICATION SÉCURISÉ':^50}")
    print(f"{Fore.CYAN}{Back.BLACK}{'='*50}{Style.RESET_ALL}\n")
    
    while True:
        print(f"\n{Fore.GREEN}╔{'═'*48}╗")
        print(f"{Fore.GREEN}║{Fore.YELLOW}{'MENU PRINCIPAL':^48}{Fore.GREEN}║")
        print(f"{Fore.GREEN}╠{'═'*48}╣")
        print(f"{Fore.GREEN}║  {Fore.CYAN}1{Fore.WHITE} - Signup (Inscription)                       {Fore.GREEN}║")
        print(f"{Fore.GREEN}║  {Fore.CYAN}2{Fore.WHITE} - Signin (Connexion)                         {Fore.GREEN}║")
        print(f"{Fore.GREEN}║  {Fore.CYAN}3{Fore.WHITE} - Exit (Quitter)                             {Fore.GREEN}║")
        print(f"{Fore.GREEN}╚{'═'*48}╝{Style.RESET_ALL}")
        
        choix = input(f"\n{Fore.MAGENTA}➤ Choisissez une option: {Style.RESET_ALL}").strip()
        
        if choix == '1':
            signup()
        elif choix == '2':
            signin()
        elif choix == '3':
            print(f"\n{Fore.YELLOW} Au revoir! Merci d'avoir utilisé notre système.{Style.RESET_ALL}\n")
            break
        else:
            print(f"{Fore.RED} Option invalide! Choisissez 1, 2 ou 3.{Style.RESET_ALL}")

if __name__ == "__main__":
    menu_principal()