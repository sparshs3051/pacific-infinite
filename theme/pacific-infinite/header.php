<?php if ( ! defined( 'ABSPATH' ) ) { exit; } ?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo( 'charset' ); ?>">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="pit-skip" href="#main">Skip to content</a>
<header class="pit-header">
	<div class="pit-wrap">
		<?php echo pit_brand(); ?>
		<button class="pit-burger" type="button" aria-expanded="false" aria-controls="pit-nav" aria-label="Menu"><span></span><span></span><span></span></button>
		<nav id="pit-nav" class="pit-nav" aria-label="Main">
			<?php wp_nav_menu( array( 'theme_location' => 'primary', 'container' => false, 'depth' => 2, 'fallback_cb' => false ) ); ?>
			<a class="pit-btn" href="<?php echo esc_url( pit_url( 'contact-us' ) . '#enquiry' ); ?>">Request a Quote</a>
		</nav>
	</div>
</header>
<main id="main" class="pit-page">
