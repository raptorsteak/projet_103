echo "install/update of all the packages"
echo "list of all packages that will be installed:"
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

echo "moving jail.local"
sudo mv jail.local /etc/fail2ban/

echo "create directory for website"
mkdir ~/website
mv server.py ~/website

echo "moving site.service"
sudo mv site@.service /etc/systemd/system/

echo "starting all services"
sudo systemctl enable site@$(whoami).service
sudo systemctl start site@$(whoami).service
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
sudo systemctl restart fail2ban
