%global	kmod_name xone
%global	debug_package %{nil}

# Build flags are inherited from the kernel
%undefine _auto_set_build_flags

%if 0%{?rhel}
%bcond kabi 1
%endif

# kABI kernel modules only on RHEL
%if 0%{?fedora}
%bcond kabi 0
%endif

%{!?kversion: %global kversion %(uname -r)}

Name:           kmod-%{kmod_name}
Version:        0.6.2
# Keep in sync with xone-kmod, its metapackage has the same name:
Release:        1%{?dist}
Summary:        Linux kernel driver for Xbox One and Xbox Series X|S accessories
License:        GPL-2.0-or-later
URL:            https://github.com/dlundqvist/%{kmod_name}

Source0:        %{url}/archive/v%{version}.tar.gz#/%{kmod_name}-%{version}.tar.gz

BuildRequires:  elfutils-libelf-devel
BuildRequires:  gcc
BuildRequires:  kernel-devel
BuildRequires:  kernel-rpm-macros
BuildRequires:  kmod
BuildRequires:  redhat-rpm-config

Provides:       %{kmod_name}-kmod = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       %{kmod_name}-kmod-common >= %{?epoch:%{epoch}:}%{version}
Requires:       kmod-xpadneo
Requires:       kmod-xpad-noone
Requires:       module-init-tools

%if %{with kabi}
BuildRequires:  kernel-abi-stablelists
Provides:       kabi-modules = %{kversion}
%else
Requires:       kernel-uname-r = %{kversion}
%endif

%description
Linux kernel driver for Xbox One and Xbox Series X|S accessories.

This package provides the %{kmod_name} kernel module(s) built for the Linux kernel
using the family of processors.

%prep
%autosetup -p1 -n %{kmod_name}-%{version}

find . -type f -name '*.c' -exec sed -i "s/#VERSION#/%{version}/" {} \;

%build
make -C %{_usrsrc}/kernels/%{kversion} M=$PWD modules

%install
export INSTALL_MOD_PATH=%{buildroot}%{_prefix}
export INSTALL_MOD_DIR=extra/%{kmod_name}
make -C %{_usrsrc}/kernels/%{kversion} M=$PWD modules_install

%if %{with kabi}
install -d %{buildroot}%{_sysconfdir}/depmod.d/
for module in *.ko; do
    echo "override ${module%.ko} * weak-updates/%{kmod_name}"
done > %{buildroot}%{_sysconfdir}/depmod.d/kmod-%{kmod_name}.conf
%endif

# Remove the unrequired files.
rm -f %{buildroot}%{_prefix}/lib/modules/%{kversion}/modules.*

find %{buildroot} -type f -name '*.ko' | xargs %{__strip} --strip-debug
find %{buildroot} -type f -name '*.ko' | xargs xz

%if %{with kabi}

%post
if [ -e "/boot/System.map-%{kversion}" ]; then
    %{_sbindir}/depmod -aeF "/boot/System.map-%{kversion}" "%{kversion}" > /dev/null || :
fi
modules=( $(find %{_prefix}/lib/modules/%{kversion}/extra/%{kmod_name} | grep '\.ko.xz$') )
if [ -x "%{_sbindir}/weak-modules" ]; then
    printf '%s\n' "${modules[@]}" | %{_sbindir}/weak-modules --add-modules
fi

%preun
rpm -ql kmod-%{kmod_name}-%{version}-%{release} | grep '\.ko.xz$' > %{_var}/run/rpm-kmod-%{kmod_name}-modules

%postun
if [ -e "/boot/System.map-%{kversion}" ]; then
    %{_sbindir}/depmod -aeF "/boot/System.map-%{kversion}" "%{kversion}" > /dev/null || :
fi
modules=( $(cat %{_var}/run/rpm-kmod-%{kmod_name}-modules) )
rm %{_var}/run/rpm-kmod-%{kmod_name}-modules
if [ -x "%{_sbindir}/weak-modules" ]; then
    printf '%s\n' "${modules[@]}" | %{_sbindir}/weak-modules --remove-modules
fi

%else

%post
if [ -e "/boot/System.map-%{kversion}" ]; then
    %{_sbindir}/depmod -aeF "/boot/System.map-%{kversion}" "%{kversion}" > /dev/null || :
fi

%postun
if [ -e "/boot/System.map-%{kversion}" ]; then
    %{_sbindir}/depmod -aeF "/boot/System.map-%{kversion}" "%{kversion}" > /dev/null || :
fi

%endif

%files
%license LICENSE
%{_prefix}/lib/modules/%{kversion}/extra/*
%if %{with kabi}
%config %{_sysconfdir}/depmod.d/kmod-%{kmod_name}.conf
%endif

%changelog
* Mon Dec 28 2026 Simone Caronni <negativo17@gmail.com> - 0.6.2-1
- Update to 0.6.2.

* Fri Dec 25 2026 Simone Caronni <negativo17@gmail.com> - 0.6.1-1
- Update to 0.6.1.

* Thu Dec 24 2026 Simone Caronni <negativo17@gmail.com> - 0.6.0-2
- First build.
