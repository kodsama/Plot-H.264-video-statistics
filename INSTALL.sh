#!/bin/bash

# Installation script to ensure that every dependency is installed for this software.
# Created to support debian/ubuntu distributions

#List packet names per distribution
APPS_DEBIAN="mplayer python python-matplotlib python-matplotlib-data python-numpy"

SEPARATOR="=============================="

#root ?
if [ "$UID" -ne 0 ] ; then
    echo $SEPARATOR ; echo "Please run this installer as root" ; echo $SEPARATOR
    exit
fi

#Setup logfile
LOGFILE=INSTALL_failure.log
mkfifo ${LOGFILE}.pipe
tee < ${LOGFILE}.pipe $LOGFILE &
exec &> ${LOGFILE}.pipe
rm ${LOGFILE}.pipe

#detect OS and linux distribution
OS=`uname -s`
REV=`uname -r`
VER=``
MACH=`uname -m`

if [ "${OS}" = "Linux" ] ; then
    KERNEL=`uname -r`
    if [ -f /etc/redhat-release ] ; then
        DIST='RedHat'
        PSUEDONAME=`cat /etc/redhat-release | sed s/.*\(// | sed s/\)//`
        REV=`cat /etc/redhat-release | sed s/.*release\ // | sed s/\ .*//`
    elif [ -f /etc/SuSE-release ] ; then
        DIST=`cat /etc/SuSE-release | tr "\n" ' '| sed s/VERSION.*//`
        REV=`cat /etc/SuSE-release | tr "\n" ' ' | sed s/.*=\ //`
    elif [ -f /etc/mandrake-release ] ; then
        DIST='Mandrake'
        PSUEDONAME=`cat /etc/mandrake-release | sed s/.*\(// | sed s/\)//`
        REV=`cat /etc/mandrake-release | sed s/.*release\ // | sed s/\ .*//`
    elif [ -f /etc/debian_version ] ; then
        DIST="Debian"
        REV="`cat /etc/debian_version`"
    fi
    if [ -f /etc/UnitedLinux-release ] ; then
        DIST="${DIST}[`cat /etc/UnitedLinux-release | tr "\n" ' ' | sed s/VERSION.*//`]"
    fi
    OSSTR="${OS} ${DIST} ${REV} (${PSUEDONAME} ${KERNEL} ${MACH})"
    echo $SEPARATOR ; echo "Detected that we are in ${OSSTR}" ; echo $SEPARATOR
else
    echo $SEPARATOR ; echo "OS ${OS} not supported" ; echo $SEPARATOR
    exit
fi

if [ "${OS}" = "Linux" ] ; then
    if [ "$DIST" == "Debian" ] ; then
        echo $SEPARATOR ; echo "Update package list" ; echo $SEPARATOR
#         apt-get update
        echo $SEPARATOR ; echo "Install packages" ; echo $SEPARATOR
        for fname in $APPS_DEBIAN
        do
            PKG_OK=$(dpkg-query -W --showformat='${Status}\n' '$fname' | grep "installed")
            if [ "" == "$PKG_OK" ]; then
                echo "Installing $fname"
                apt-get --force-yes --yes install $fname
            else
                echo "$fname seems already installed"
            fi
        done
    else
        echo $SEPARATOR ; echo "Unsupported OS"
        echo "Unable to handle ${OS}, maybe you can support it then ?"
        echo $SEPARATOR
    fi
fi

if [ $(grep -c Unable $LOGFILE) -ne 0 ] || [ $(grep -c /var/lib/dpkg/lock $LOGFILE) -ne 0 ] ; then
    echo $SEPARATOR ; echo "Installation FAILED !" ; echo $SEPARATOR
    echo "Please check INSTALL_failure.log"
    echo $SEPARATOR
else
    echo $SEPARATOR ; echo "Installation DONE !" ; echo $SEPARATOR
    rm -f INSTALL_failure.log
fi
exit
