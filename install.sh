echo "installation/mise a jour des utilitaires"
echo "liste des paquets installer dans ce script :"
echo "- wireshark"
echo "- Fail2Ban"
echo "- GNuPG"
echo "- openSSL"
echo "- nftables"
echo "- git"
echo "- putty"
echo "- Aircrack-ng"
echo "- vscode lite"
sudo apt install -y wireshark
sudo apt install -y putty
sudo apt install -y fail2ban
sudo apt install -y gnupg
sudo apt install -y openssl
sudo apt install -y nftables
sudo apt install -y git
sudo apt install -y aircrack-ng
sudo apt install -y code

sudo mv jail.local /etc/fail2ban/
sudo mv site.service /etc/systemd/system/
sudo systemctl enable site.service
sudo systemctl start site.service
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
sudo systemctl restart fail2ban
