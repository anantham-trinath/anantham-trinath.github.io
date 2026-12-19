import profile from "@/data/profile";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import AuthorCard from "@/components/teaching/AuthorCard";

// Avatar in the teaching top bar; opens the instructor's profile details.
const InstructorMenu = () => {
  const { personal } = profile;

  return (
    <Popover>
      <PopoverTrigger
        aria-label={`About ${personal.name}`}
        className="flex items-center gap-2 rounded-full p-0.5 pr-0.5 text-sm transition-colors hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary md:pr-3"
      >
        <img
          src={personal.avatar}
          alt=""
          className="h-8 w-8 shrink-0 rounded-full object-cover ring-2 ring-primary/30"
        />
        <span className="hidden font-medium md:inline">{personal.firstName}</span>
      </PopoverTrigger>
      <PopoverContent align="end" sideOffset={8} className="w-[min(22rem,calc(100vw-2rem))] rounded-2xl p-4">
        <AuthorCard showBio />
      </PopoverContent>
    </Popover>
  );
};

export default InstructorMenu;
