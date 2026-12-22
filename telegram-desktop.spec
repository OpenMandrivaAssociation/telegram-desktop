# Build conditionals (with - OFF, without - ON)...
# FIXME as of 2.8.1, telegram-desktop crashes on startup with
# an illegal instruction while calling global constructors
# if built with clang.
# It works fine when built with gcc - but we need to figure
# out why at some point.
%bcond_with clang
%bcond_without spellcheck
%bcond_without fonts
%bcond_without ipo
%bcond_without mindbg
%bcond_without gsl
# 7.2+ can shape text with Pango to match GNOME/XSettings hinting.
# Off: we already have the Qt shaper, and Pango pulls in the GNOME stack.
%bcond_with pango

# Telegram Desktop's constants...
%global appname tdesktop
%global launcher telegramdesktop
%global tarsuffix -full

# Telegram API tokens...
%global apiid 208164
%global apihash dfbe1bc42dc9d20507e17d1814cc2f0a

# Applying workaround to RHBZ#1559007...
%if %{with clang}
%global optflags %(echo %{optflags} | sed -e 's/-mcet//g' -e 's/-fcf-protection//g' -e 's/-fstack-clash-protection//g' -e 's/$/ -Qunused-arguments -Wno-unknown-warning-option/') -I%{_includedir}/minizip -Wno-missing-template-arg-list-after-template-kw
%else
%global optflags %{optflags} -fno-lto -I%{_includedir}/minizip -Wno-missing-template-arg-list-after-template-kw
%endif

%global build_ldflags %(echo %{build_ldflags} -Wl,-z,notext)

# Decrease debuginfo verbosity to reduce memory consumption...
%if %{with mindbg}
%global optflags %(echo %{optflags} | sed 's/-g3 /-gdwarf-5 -g1 /')
%endif
# optflags are -Os and then -O3; the last -O wins. The cmake macro copies
# that string into CMAKE_CXX_FLAGS and CMAKE_CXX_FLAGS_RELEASE. -O3 on the
# Telegram PCH OOMs znver1 at -j2 (671629) and at -j1 (671684).
%global optflags %(echo %{optflags} | sed -e 's/ -O3 / -O2 /g' -e 's/ -O3$/ -O2/')
# dwz on the Telegram binary OOMs/fails in %%install after a successful link.
%global _find_debuginfo_dwz_opts %{nil}
%undefine _debugsource_packages
# find-debuginfo is killed on the Telegram binary on znver1 (712049).
%ifarch znver1
%global debug_package %{nil}
%endif

Name: telegram-desktop
# before every upgrade
# try to up tg_owt project first
Version:	7.5.4
Release:	1
Group:	Networking/Instant Messenger

# Application and 3rd-party modules licensing:
# * Telegram Desktop - GPLv3+ with OpenSSL exception -- main tarball;
# * tdesktop-rust - MIT and Apache-2.0 and GPLv3+ -- static library
#   (tlottie, wallet-engine, tinyasr). tinylid ships no upstream license file.
# * twidget (TelegramWidgetHelper) - BSD-3-Clause -- static library built here.
#   Its crates.io dependencies are vendored (MIT and Apache-2.0).
# * qt_functions.cpp - LGPLv3 -- build-time dependency.
License: GPLv3+ and LGPLv2+ and LGPLv3 and MIT and Apache-2.0 and BSD-3-Clause
URL: https://github.com/telegramdesktop/%{appname}
Summary: Telegram Desktop official messaging app

# Source files...
# Upstream frequently forgets to make the -full release. When that happens,
# use the package-source.sh script in this repository.
Source0: https://github.com/telegramdesktop/tdesktop/releases/download/v%{version}/%{appname}-%{version}%{tarsuffix}.tar.gz
# cargo vendor of Telegram/ThirdParty/twidget/rust.
# 7.5.4 adds libprisma and a git checkout of UnigramDev/regress, so the
# 7.4.7 vendor tree cannot be reused. cargo's working directory is outside
# the source tree, so the vendor patch passes the source replacement on
# the command line. The build has no network.
Source1: twidget-7.5.4-rust-vendor.tar.xz

Requires: hicolor-icon-theme

# 7.5.4 needs tinyasr C API version 8 (tinyasr_set_para, and
# tinyasr_session_new takes a trailing low_cpu argument). Do not link 7.5.3.
BuildRequires: pkgconfig(tdesktop_rust) >= 7.5.4
# 7.5 builds TelegramWidgetHelper from twidget. The workspace asks for rust 1.96.
BuildRequires: cargo >= 1.96

# Telegram Desktop require patched version of lxqt-qtplugin.
# Pull Request pending: https://github.com/lxqt/lxqt-qtplugin/pull/52
Provides: bundled(lxqt-qtplugin) = 0.14.0~git

# Compilers and tools...
BuildRequires: desktop-file-utils
BuildRequires: cmake

# Development packages for Telegram Desktop...
BuildRequires: cmake(Microsoft.GSL)
BuildRequires: pkgconfig(protobuf)
BuildRequires: mapbox-variant-devel
BuildRequires: pkgconfig(libavcodec)
BuildRequires: pkgconfig(libavformat)
BuildRequires: pkgconfig(xkbcommon)
# For __printflike
BuildRequires: pkgconfig(libbsd)
BuildRequires: cmake(ECM)
BuildRequires: cmake(tl-expected)
BuildRequires: pkgconfig(libyuv)
BuildRequires: qr-code-generator-devel
BuildRequires: qr-code-generator-c++-devel
BuildRequires: pkgconfig(openal)
BuildRequires: pkgconfig(tgvoip)
BuildRequires: pkgconfig(xcb-keysyms)
BuildRequires: libstdc++-devel
BuildRequires: range-v3-devel
BuildRequires: atomic-devel
BuildRequires: boost-devel
BuildRequires: pkgconfig(openssl)
BuildRequires: pkgconfig(minizip)
BuildRequires: pkgconfig(libxxhash)
BuildRequires: appstream-util
BuildRequires: pkgconfig(opus)
BuildRequires: pkgconfig(liblzma)
BuildRequires: pkgconfig(json11)
BuildRequires: pkgconfig(liblz4)
BuildRequires: pkgconfig(libjpeg)
BuildRequires: pkgconfig(hunspell)
BuildRequires: pkgconfig(alsa)
BuildRequires: pkgconfig(libpulse)
BuildRequires: pkgconfig(openh264)
BuildRequires: pkgconfig(vpx)
BuildRequires: pkgconfig(rnnoise)
BuildRequires: pkgconfig(libzip)
# FIXME is this really necessary? It's there because
# cppgir forces -lstdc++fs, but that may not actually
# be needed...
BuildRequires: stdc++-static-devel
BuildRequires: cmake(fmt)
BuildRequires: cmake(ada)
BuildRequires: cmake(RapidJSON)
BuildRequires: pkgconfig(libfido2)
BuildRequires: pkgconfig(gio-2.0)
BuildRequires: pkgconfig(gio-unix-2.0)
# Upstream skips the glibmm external. The Qt portal port does not include
# glibmm. cppgir still generates the webview D-Bus interface.
BuildRequires: pkgconfig(gobject-introspection-1.0)
%if %{with pango}
BuildRequires: pkgconfig(pangocairo)
BuildRequires: pkgconfig(pangoft2)
%endif
BuildRequires: qmake-qt6
BuildRequires: qt6-qtbase-tools
BuildRequires: cmake(Qt6)
BuildRequires: cmake(Qt6Core)
BuildRequires: cmake(Qt6Core5Compat)
BuildRequires: cmake(Qt6DBus)
BuildRequires: cmake(Qt6Network)
BuildRequires: cmake(Qt6Gui)
BuildRequires: cmake(Qt6GuiPrivate)
BuildRequires: pkgconfig(vulkan)
BuildRequires: vulkan-headers
BuildRequires: cmake(Qt6ShaderTools)
BuildRequires: cmake(Qt6Svg)
BuildRequires: cmake(Qt6WaylandClient)
BuildRequires: cmake(Qt6OpenGL)
BuildRequires: cmake(Qt6OpenGLWidgets)
BuildRequires: cmake(Qt6Qml)
BuildRequires: cmake(Qt6Quick)
BuildRequires: cmake(Qt6QuickWidgets)
BuildRequires: cmake(Qt6Widgets)
BuildRequires: cmake(Qt6WaylandClient)
BuildRequires: cmake(Qt6WaylandCompositor)
BuildRequires: cmake(Qt6WebEngineWidgets)
BuildRequires: cmake(Qt6Positioning)
BuildRequires: cmake(KF6CoreAddons)
BuildRequires: cmake(tg_owt)
BuildRequires: tdlib-static
BuildRequires: wayland-devel
BuildRequires: qt6-qtwayland
BuildRequires: mold
BuildRequires: ninja
%ifarch %{x86_64} %{ix86}
BuildRequires: yasm
%endif
# FIXME At some point the cmake files should stop looking
# for libraries that aren't being used
#BuildRequires: cmake(Qt5Svg)
#BuildRequires: cmake(KF5CoreAddons)

%if %{with spellcheck}
BuildRequires: enchant2-devel
BuildRequires: glib2.0-devel
%endif

%if %{with clang}
BuildRequires: llvm
%endif

%if %{with fonts}
Requires: open-sans-fonts
%endif

%patchlist
tdesktop-4.11.3-system-libyuv.patch
tdesktop-4.6.5-workaround-assert-on-startup.patch
tdesktop-2.3.2-no-underlinking.patch
tdesktop-4.11.3-zlib-ng.patch
tdesktop-3.3.2-system-minizip.patch
tdesktop-7.2.9-qtify-moc.patch
tdesktop-7.2.9-webauthn-automoc.patch
tdesktop-7.2.9-libbase-automoc.patch
tdesktop-7.2.9-webengine-link.patch
tdesktop-7.4.7-widget-helper-vendor.patch
tdesktop-7.5.0-qtify-refresh.patch

%description
Telegram is a non-profit cloud-based instant messaging service.
Users can send messages and exchange photos, videos, stickers,
audio and files of any type.
Its client-side code is open-source software but the source code
for recent versions is not always immediately published, whereas
its server-side code is closed-source and proprietary.
The service also provides APIs to independent developers.

%prep
export LC_ALL=en_US.utf-8
# Unpacking Telegram Desktop source archive...
%autosetup -p1 -n %{appname}-%{version}%{tarsuffix}
tar -C Telegram/ThirdParty/twidget/rust -xf %{SOURCE1}

# Unbundling libraries...
rm -rf Telegram/ThirdParty/{Catch,GSL,QR,SPMediaKeyTap,expected,libdbusmenu-qt,libtgvoip,lz4,variant,xxHash,mallocng,minizip,zlib}

# FIXME we currently DISABLE_QT_PLUGINS because they break the build
export PATH=%{_libdir}/qt6/bin:$PATH
# tg_owt public headers include gio/gio.h; pass glib flags at cmake time (not spec parse time)
export CXXFLAGS="${CXXFLAGS:-%{optflags}} $(pkg-config --cflags gio-2.0)"
export CFLAGS="${CFLAGS:-%{optflags}} $(pkg-config --cflags gio-2.0)"
%ifarch znver1
# ninja -j1 still SIGKILLs (137) an -O2 compile of the larger boxes.
CXXFLAGS="${CXXFLAGS} -O1"
CFLAGS="${CFLAGS} -O1"
export CXXFLAGS CFLAGS
%endif
%cmake -G Ninja \
	-DCMAKE_CXX_STANDARD=20 \
	-DCMAKE_BUILD_TYPE=Release \
	-DDESKTOP_APP_QT6:BOOL=ON \
	-DQT_VERSION_MAJOR=6 \
	-DDESKTOP_APP_DISABLE_JEMALLOC:BOOL=ON \
%if %{without spellcheck}
	-DDESKTOP_APP_DISABLE_SPELLCHECK:BOOL=ON \
%endif
%if %{without fonts}
	-DDESKTOP_APP_USE_PACKAGED_FONTS:BOOL=OFF \
%endif
%if %{with ipo} && %{with mindbg} && %{without clang}
    	-DDESKTOP_APP_ENABLE_IPO_OPTIMIZATIONS:BOOL=ON \
%endif
	-DTDESKTOP_API_ID=%{apiid} \
	-DTDESKTOP_API_HASH=%{apihash} \
	-DDESKTOP_APP_USE_PACKAGED:BOOL=ON \
	-DDESKTOP_APP_USE_PACKAGED_GSL:BOOL=OFF \
	-DDESKTOP_APP_USE_PACKAGED_EXPECTED:BOOL=ON \
	-DDESKTOP_APP_USE_PACKAGED_VARIANT:BOOL=ON \
	-DDESKTOP_APP_USE_PACKAGED_QRCODE:BOOL=ON \
	-DDESKTOP_APP_USE_GLIBC_WRAPS:BOOL=OFF \
	-DDESKTOP_APP_DISABLE_CRASH_REPORTS:BOOL=ON \
	-DDESKTOP_APP_DISABLE_QT_PLUGINS:BOOL=ON \
%if %{with pango}
	-DDESKTOP_APP_USE_PANGO:BOOL=ON \
%else
	-DDESKTOP_APP_USE_PANGO:BOOL=OFF \
%endif
	-DTDESKTOP_USE_PACKAGED_TGVOIP:BOOL=OFF \
	-DTDESKTOP_DISABLE_REGISTER_CUSTOM_SCHEME:BOOL=ON \
	-DTDESKTOP_DISABLE_DESKTOP_FILE_GENERATION:BOOL=ON \
	-DTDESKTOP_LAUNCHER_BASENAME=%{launcher}

%build
touch build/changelog.txt

%global _lto_cflags %{_lto_cflags} -ffat-lto-objects
CFLAGS="%{optflags} -fPIC -g1 -Wl,-v -fuse-ld=mold"

# PCH stays on: the sources use names that only the precompiled header
# provides. znver1 is -O1 and one job: a second -O2 compile is killed.
# x86_64 at one job reached 2344/2522 when mock's 10 hour rpmbuild
# timeout expired (694428), so that arch gets two jobs. aarch64 stays at four.
%ifarch aarch64
RPM_BUILD_NCPUS=4
%elifarch x86_64
RPM_BUILD_NCPUS=2
%else
RPM_BUILD_NCPUS=1
%endif
%ninja_build -C build

%install
%ninja_install -C build
%ifarch znver1
# Drop DWARF before the debug post. debugedit of this binary is killed.
%{__strip} --strip-unneeded %{buildroot}%{_bindir}/Telegram
%{__strip} --strip-unneeded %{buildroot}%{_libexecdir}/TelegramDesktop/TelegramWidgetHelper
%endif

%check
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/org.telegram.desktop.metainfo.xml
# validate hates "SingleMainWindow"
#desktop-file-validate %{buildroot}%{_datadir}/applications/%{launcher}.desktop

%files
%doc README.md changelog.txt
%license LICENSE LEGAL
%{_bindir}/Telegram
%dir %{_libexecdir}/TelegramDesktop
%{_libexecdir}/TelegramDesktop/TelegramWidgetHelper
%{_datadir}/applications/org.telegram.desktop.desktop
%{_datadir}/icons/hicolor/*/apps/*.*
%{_datadir}/dbus-1/services/org.telegram.desktop.service
%optional %{_metainfodir}/org.telegram.desktop.metainfo.xml
