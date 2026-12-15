<?php
/** Pacific Infinite theme bootstrap. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

define( 'PIT_VERSION', '1.0.0' );
define( 'PIT_FONTS', 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Montserrat:wght@600;700;800&display=swap' );

require get_template_directory() . '/inc/settings.php';
require get_template_directory() . '/inc/forms.php';
require get_template_directory() . '/inc/projects.php';
require get_template_directory() . '/inc/seo.php';
require get_template_directory() . '/inc/setup.php';

add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'custom-logo', array( 'height' => 120, 'width' => 520, 'flex-height' => true, 'flex-width' => true ) );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script' ) );
	add_theme_support( 'editor-styles' );
	add_editor_style( array( 'assets/css/site.css', PIT_FONTS ) );
	register_nav_menus( array( 'primary' => 'Main navigation', 'footer' => 'Footer quick links' ) );
} );

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'pit-fonts', PIT_FONTS, array(), null );
	$css = get_template_directory() . '/assets/css/site.css';
	wp_enqueue_style( 'pit-site', get_template_directory_uri() . '/assets/css/site.css', array(), filemtime( $css ) );
	$js = get_template_directory() . '/assets/js/site.js';
	wp_enqueue_script( 'pit-site', get_template_directory_uri() . '/assets/js/site.js', array(), filemtime( $js ), true );
} );

/** Permalink of a page created by the theme. */
function pit_url( $slug ) {
	if ( 'home' === $slug ) { return home_url( '/' ); }
	$page = get_page_by_path( $slug );
	return $page ? get_permalink( $page ) : home_url( '/' . $slug . '/' );
}

/** Logo: the one set in the Customizer, otherwise the P mark plus the company name in text. */
function pit_brand( $light = false ) {
	$logo = get_theme_mod( 'custom_logo' );
	if ( $logo && ! $light ) {
		return '<a class="pit-brand" href="' . esc_url( home_url( '/' ) ) . '">' . wp_get_attachment_image( $logo, 'full', false, array( 'class' => 'custom-logo', 'alt' => get_bloginfo( 'name' ) ) ) . '</a>';
	}
	$file  = $light ? 'logo-mark-light.png' : 'logo-mark.png';
	$words = explode( ' ', get_bloginfo( 'name' ) );
	$last  = count( $words ) > 1 ? array_pop( $words ) : '';
	return '<a class="pit-brand" href="' . esc_url( home_url( '/' ) ) . '"><img src="' . esc_url( get_template_directory_uri() . '/assets/img/' . $file ) . '" alt="" width="52" height="46"><span><b>'
		. esc_html( strtoupper( implode( ' ', $words ) ) ) . '</b><small>' . esc_html( strtoupper( $last ) ) . '</small></span></a>';
}

add_action( 'wp_head', function () {
	if ( ! has_site_icon() ) {
		echo '<link rel="icon" href="' . esc_url( get_template_directory_uri() . '/assets/img/site-icon.png' ) . '">' . "\n";
	}
	$ga = get_theme_mod( 'pit_ga_id' );
	if ( $ga && preg_match( '/^G-[A-Z0-9]+$/', $ga ) && ! is_user_logged_in() ) {
		echo '<script async src="https://www.googletagmanager.com/gtag/js?id=' . esc_attr( $ga ) . '"></script>';
		echo "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','" . esc_js( $ga ) . "');</script>\n";
	}
} );
