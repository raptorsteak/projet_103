# SAE_103
**Procedures for first installation :**
    Install all the needed packages:
    Create a temporary directory with 
    `mkdir ~/git_temp && cd ~/git_temp`
    download the latest setup file from our github repository with 
    `git clone https://github.com/raptorsteak/projet_103.git`
    Move to the git repository with `cd projet_103`
    If you execute the following command `ls -l` you’re supposed to see the arborescence of the project

Give the permission for the execution with 
`chmod 777 install.sh
    Start the installation script with 
    ./install.sh`

  Once this is done downloading, the files *jail.local* and *site.service* are supposed to be moved to their respective place.
  You can then reboot the computer with sudo reboot
